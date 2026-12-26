import { Hono, type Context } from 'hono'
import legacy from '../cs61a/legacy.json'
import manifest from '../cs61a/catalog.json'
import labs from '../cs61a/labs.json'
import projects from '../cs61a/projects.json'
import java from '../cs61b/catalog.json'
import type { Env } from './index'

type Question = { title:string, optional:boolean, tests:string[], selectors:string[], labels?:string[], interactive?:boolean }
type Groups = Record<string,Question>
export type Assignment = {
  code?:string, directory?:string, title:string, lang:string, course:Groups, courseVersion:string, extra?:Groups, extraVersion?:string
}
export const originalExtra:Groups=legacy.groups
export const assignments: Record<string,Assignment> = {...manifest, ...labs, ...projects}
export const javaAssignments:Record<string,Assignment> = java
export function assignment(hw:unknown, course?:'61a'|'61b') {
  if (typeof hw !== 'string') return
  if (course !== '61b' && Object.hasOwn(assignments,hw)) return assignments[hw]
  if (course !== '61a' && Object.hasOwn(javaAssignments,hw)) return javaAssignments[hw]
}
type C = Context<Env>
type User = {owner:string,label:string}

export function berkeley(session:(c:C)=>Promise<User|null>, digest:(s:string)=>Promise<string>, random:()=>string, course:'61a'|'61b'='61a') {
  const isJava = course === '61b'
  const table = isJava ? 'cs61b_keys' : 'cs61a_keys'
  const prefix = isJava ? 'mb_' : 'ma_'
  const name = isJava ? 'CS 61B' : 'CS 61A'
  const api=new Hono<Env>()
  const github=async (c:C)=>{
    const user=await session(c)
    if(user?.owner.startsWith('github:')) return user
  }
  const cli=async (c:C)=>{
    const token=c.req.header('Authorization')?.match(/^Bearer (m[ab]_[a-f0-9]{64})$/)?.[1]
    if(token?.startsWith(prefix)) return c.env.DB.prepare(`SELECT owner FROM ${table} WHERE digest=? AND expires>unixepoch()`)
      .bind(await digest(token)).first<string>('owner')
  }
  const unauthorized=(c:C)=>c.json({error:name+' 密钥无效或已过期，请重新运行 python3 mograde.py login。'},401)
  api.post('/key',async c=>{
    const user=await github(c)
    if(!user) return c.json({error:'请先通过 GitHub 登录'},403)
    const body=await c.req.json<{action?:unknown}>().catch(()=>null)
    if(body?.action==='revoke'){
      await c.env.DB.prepare(`DELETE FROM ${table} WHERE owner=?`).bind(user.owner).run()
      return c.json({ok:true})
    }
    if(body?.action!=='issue')return c.json({error:'未知操作'},400)
    const key=prefix+random()
    await c.env.DB.prepare(`INSERT OR REPLACE INTO ${table} VALUES(?,?,unixepoch()+2592000)`)
      .bind(user.owner,await digest(key)).run()
    return c.json({key})
  })
  api.get('/status',async c=>{
    const hw=assignment(c.req.query('hw'),course)
    const track=c.req.query('track')||'course'
    if(!hw || (track!=='course' && track!=='extra') || !hw[track])return c.json({error:'暂无这份作业或加测'},404)
    const previous=track==='extra' && c.req.query('hw')==='cs61a-hw01' && c.req.query('legacy')==='1'
    const version=previous?legacy.version:track==='extra'?hw.extraVersion!:hw.courseVersion
    const browser=c.req.header('Authorization')===undefined
    const user=browser?await github(c):undefined
    const owner=browser?user?.owner:await cli(c)
    if(!browser&&!owner)return unauthorized(c)
    const base={label:user?.label??null,version}
    if(!owner)return c.json({...base,scores:[],history:[],active:false})
    const db=c.env.DB
    const [scores,history,active]=await db.batch([
      db.prepare('SELECT problem,max(passed) AS best,count(*) AS attempts FROM attempts WHERE owner=? AND version=? GROUP BY problem').bind(owner,version),
      db.prepare('SELECT id,problem,passed,total,checks,created FROM attempts WHERE owner=? AND version=? ORDER BY id DESC LIMIT 40').bind(owner,version),
      db.prepare(`SELECT expires FROM ${table} WHERE owner=? AND expires>unixepoch()`).bind(owner)
    ])
    return c.json({...base,scores:scores.results,history:history.results,active:!!active.results.length})
  })
  api.post('/submit',async c=>{
    const owner=await cli(c)
    if(!owner)return unauthorized(c)
    const body=await c.req.json<Record<string,unknown>>().catch(()=>null)
    const hw=assignment(body?.hw,course)
    const track=body?.track
    const invalid=()=>c.json({error:'题号、版本或检查点与作业不一致，请检查作业包。'},400)
    if(!hw||!body||(track!=='course'&&track!=='extra'))return invalid()
    const groups=hw[track]
    const version=track==='extra'?hw.extraVersion:hw.courseVersion
    if(!groups||!version||body.version!==version||!body.results||typeof body.results!=='object'||Array.isArray(body.results))return invalid()
    const db=c.env.DB
    const statements=[]
    for(const [problem,checks] of Object.entries(body.results)){
      if(!Object.hasOwn(groups,problem)||!Array.isArray(checks)||checks.length!==groups[problem].tests.length||
         !checks.every(x=>typeof x==='boolean'))return invalid()
      statements.push(db.prepare('INSERT INTO attempts(owner,version,problem,checks,passed,total) VALUES(?,?,?,?,?,?)')
        .bind(owner,version,problem,JSON.stringify(checks),checks.filter(Boolean).length,checks.length))
    }
    if(!statements.length)return invalid()
    await db.batch(statements)
    return c.json({ok:true,version,recorded:statements.length})
  })
  return api
}
