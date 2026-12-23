import { Hono, type Context } from 'hono'
import type { Env } from './index'
import { bodyLimit } from 'hono/body-limit'

type C = Context<Env>
type Row = {id:number, revision:string, size:number, created:number}
type BlobRow = Row & {payload:ArrayBuffer|null, object_key:string|null}
const max = 256 * 1024
const columns = 'id,revision,size,created'
const retained = 10
export const isUpload = (c:C) => c.req.method === 'PUT' && /^\/api\/source\/hw[0-4]$/.test(c.req.path)

export function sources(
  browserOwner:(c:C)=>Promise<string|undefined>,
  digest:(s:string)=>Promise<string>,
  random:()=>string
) {
  const api = new Hono<Env>()
  const denied = (c:C)=>c.json({error:'请使用 GitHub 登录 MoGrade，访客不能访问源码。'},403)
  const user = async (c:C)=>{
    const owner=await browserOwner(c)
    return owner?.startsWith('github:') ? owner : undefined
  }
  async function bearer(c:C, write:boolean) {
    const token=c.req.header('Authorization')?.match(/^Bearer (m[gs]_[a-f0-9]{64})$/)?.[1]
    if (!token || !token.startsWith(write?'ms_':'mg_')) return
    const sql = write ? 'SELECT owner FROM sync_devices WHERE digest=? AND expires>unixepoch()'
      : 'SELECT owner FROM tokens JOIN source_readers USING(owner,digest) WHERE digest=? AND expires>unixepoch()'
    const owner=await c.env.DB.prepare(sql).bind(await digest(token)).first<string>('owner')
    return owner?.startsWith('github:') ? owner : undefined
  }
  api.use('/:hw/*',async (c,next)=>{
    if (!/^hw[0-4]$/.test(c.req.param('hw'))) return c.json({error:'作业不存在'},404)
    await next()
  })
  api.post('/:hw/device',async c=>{
    const owner=await user(c)
    if(!owner) return denied(c)
    const body=await c.req.json<Record<string,unknown>>().catch(()=>null)
    if(body?.action==='revoke'){
      await c.env.DB.prepare('DELETE FROM sync_devices WHERE owner=?').bind(owner).run()
      return c.json({ok:true})
    }
    if(body?.action!=='issue')return c.json({error:'请选择设备操作'},400)
    const key='ms_'+random()
    await c.env.DB.prepare('INSERT OR REPLACE INTO sync_devices VALUES(?,?,unixepoch()+15552000)')
      .bind(owner,await digest(key)).run()
    return c.json({key})
  })

  api.get('/:hw/history', async c=>{
    const owner=await user(c)
    if(!owner)return denied(c)
    const hw=c.req.param('hw')
    const [versions,pin,device]=await c.env.DB.batch<Record<string,unknown>>([
      c.env.DB.prepare('SELECT '+columns+' FROM source_versions WHERE owner=? AND hw=? ORDER BY id DESC LIMIT ?').bind(owner,hw,retained),
      c.env.DB.prepare('SELECT version_id FROM source_pins WHERE owner=? AND hw=?').bind(owner,hw),
      c.env.DB.prepare('SELECT expires FROM sync_devices WHERE owner=? AND expires>unixepoch()').bind(owner)
    ])
    return c.json({versions:versions.results,pin:pin.results[0]?.version_id??null,expires:device.results[0]?.expires??null})
  })
  // Pin a retained version for Colab. Never write to the student's computer.
  api.post('/:hw/select',async c=>{
    const owner=await user(c)
    if(!owner)return denied(c)
    const hw=c.req.param('hw')
    const id=(await c.req.json<Record<string,unknown>>().catch(()=>null))?.id
    if(id===null){
      await c.env.DB.prepare('DELETE FROM source_pins WHERE owner=? AND hw=?').bind(owner,hw).run()
    }else{
      if(typeof id!=="number"||!Number.isSafeInteger(id))return c.json({error:'无效版本'},400)
      const row=await c.env.DB.prepare('INSERT OR REPLACE INTO source_pins SELECT owner,hw,id FROM source_versions WHERE owner=? AND hw=? AND id=? RETURNING version_id')
        .bind(owner,hw,id).first()
      if(!row)return c.json({error:'版本不存在'},404)
    }
    return c.json({ok:true})
  })

  api.put('/:hw',bodyLimit({maxSize:max,onError:c=>c.json({error:'源码包超过 256 KiB'},413)}),async c=>{
    if(!isUpload(c)||c.req.header('Content-Type')!=='application/zip')return c.json({error:'请选择对应作业的源码 ZIP'},400)
    const owner=await bearer(c,true)
    if(!owner)return c.json({error:'设备未绑定或已失效，请重新绑定'},401)
    const hw=c.req.param('hw')
    const raw=await c.req.arrayBuffer()
    if(raw.byteLength>max||raw.byteLength<22||new DataView(raw).getUint32(0)!==0x504b0304)
      return c.json({error:'无效的源码包'},400)
    const revision=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),b=>b.toString(16).padStart(2,'0')).join('')
    if(c.req.header('X-Source-SHA256')!==revision)return c.json({error:'版本校验失败'},400)
    const db=c.env.DB
    const last=await db.prepare('SELECT '+columns+' FROM source_versions WHERE owner=? AND hw=? ORDER BY id DESC LIMIT 1')
      .bind(owner,hw).first<Row>()
    if(last?.revision===revision)return c.json(last)
    const bucket=c.env.SOURCES
    const key=bucket ? owner+'/'+hw+'/'+random()+'.zip' : null
    if(bucket && key)await bucket.put(key,raw,{sha256:revision})
    const [saved,,removed]=await db.batch<Record<string,unknown>>([
      db.prepare('INSERT INTO source_versions(owner,hw,revision,size,payload,object_key) VALUES(?,?,?,?,?,?) RETURNING '+columns)
        .bind(owner,hw,revision,raw.byteLength,key?null:raw,key),
      db.prepare('DELETE FROM source_pins WHERE owner=? AND hw=?').bind(owner,hw),
      db.prepare('DELETE FROM source_versions WHERE owner=? AND hw=? AND id < (SELECT id FROM source_versions WHERE owner=? AND hw=? ORDER BY id DESC LIMIT 1 OFFSET ?) RETURNING object_key')
        .bind(owner,hw,owner,hw,retained-1)
    ])
    if(bucket)for(const r of removed.results)if(typeof r.object_key==='string')await bucket.delete(r.object_key)
    return c.json(saved.results[0])
  })

  async function download(c:C,owner:string,hw:string,id?:number){
    const stmt=c.env.DB.prepare('SELECT '+columns+',payload,object_key FROM source_versions WHERE owner=? AND hw=? '+
      (id!==undefined?'AND id=?':'ORDER BY (id=(SELECT version_id FROM source_pins WHERE owner=? AND hw=?)) DESC,id DESC LIMIT 1'))
    const row=await (id!==undefined?stmt.bind(owner,hw,id):stmt.bind(owner,hw,owner,hw)).first<BlobRow>()
    if(!row)return c.json({error:'还没有这份源码，请确认桌面已同步到同一账号。'},404)
    const bytes=row.object_key ? await (await c.env.SOURCES?.get(row.object_key))?.arrayBuffer() : row.payload
    if(!bytes)return c.json({error:'版本暂时无法读取'},503)
    // D1 can return BLOB values as number arrays.
    const data=bytes instanceof ArrayBuffer?bytes:new Uint8Array(bytes)
    return c.body(data,200,{'Content-Type':'application/zip','Content-Disposition':'attachment; filename="'+hw+'.zip"',
      'X-Source-SHA256':row.revision,'X-Content-Type-Options':'nosniff','Cache-Control':'private, no-store'})
  }
  api.get('/:hw/download/:id',async c=>{
    const owner=await user(c)
    if(!owner)return denied(c)
    const id=Number(c.req.param('id'))
    if(typeof id!=="number"||!Number.isSafeInteger(id))return c.json({error:'无效版本'},400)
    return download(c,owner,c.req.param('hw'),id)
  })
  api.get('/:hw',async c=>{
    const owner=await bearer(c,false)
    if(!owner)return c.json({error:'请用 GitHub 登录，在「获取密钥」中生成允许读取源码的 Colab 密钥。'},401)
    return download(c,owner,c.req.param('hw'))
  })
  return api
}
