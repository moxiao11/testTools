import { Hono, type Context } from 'hono'
import legacy from '../cs61a/legacy.json'
import manifest from '../cs61a/catalog.json'
import labs from '../cs61a/labs.json'
import projects from '../cs61a/projects.json'
import systems from '../csapp/catalog.json'
import riscv from '../riscv/catalog.json'
import java from '../cs61b/catalog.json'
import type { Env } from './index'

type Question = { title:string, optional:boolean, archived?:boolean, tests:string[], selectors:string[], labels?:string[], points?:number[], interactive?:boolean }
type Groups = Record<string,Question>
export type Assignment = {
  mode?:string, code?:string, directory?:string, title:string, lang:string, course:Groups, courseVersion:string, extra?:Groups, extraVersion?:string
}
export const originalExtra:Groups=legacy.groups
export const assignments: Record<string,Assignment> = {...manifest, ...labs, ...projects}
export const javaAssignments:Record<string,Assignment> = java
export const systemAssignments:Record<string,Assignment> = systems
const subset=(prefix:string):Record<string,Assignment>=>
  Object.fromEntries(Object.entries(riscv).filter(([key])=>key.startsWith(prefix+'-')))
export const architectureAssignments=subset('cs61c')
export const osAssignments=subset('6s081')
const catalog = {
  '61a': { items:assignments, table:'cs61a_keys', prefix:'ma_', name:'CS 61A' },
  '61b': { items:javaAssignments, table:'cs61b_keys', prefix:'mb_', name:'CS 61B' },
  '61c': { items:architectureAssignments, table:'cs61c_keys', prefix:'mc_', name:'CS 61C' },
  '6s081': { items:osAssignments, table:'mit6s081_keys', prefix:'mo_', name:'MIT 6.S081' },
  csapp: { items:systemAssignments, table:'csapp_keys', prefix:'ms_', name:'CS:APP' },
}
type Course = keyof typeof catalog
export function assignment(hw:unknown, course?:Course) {
  if (typeof hw !== 'string') return
  for(const {items} of course ? [catalog[course]] : Object.values(catalog)) {
    if (Object.hasOwn(items,hw)) return items[hw]
  }
}

// Personal logs and previous editions have their own identity. They never
// raise or lower the denominator of the public test suite.
const manual=systemAssignments['csapp-attacklab']
type Best = {version:string,problem:string,best:number}
function progress(items:Record<string,Assignment>,rows:Best[],personal=0){
  const labs:Record<string,{passed:number,total:number}>={}
  const supplemental={passed:0,total:0}
  let passed=0, total=0
  for(const [id,item] of Object.entries(items)){
    if(item.mode==='archive')continue
    if(item.mode==='manual'){
      labs[id]={passed:personal,total:item.course.q1.tests.length}
      continue
    }
    const counts={passed:0,total:0}
    const local={passed:0,total:0}
    for(const [q,group] of Object.entries(item.course)){
      if(group.archived)continue
      const target=group.optional?local:counts
      target.passed+=rows.find(x=>x.version===item.courseVersion && x.problem===q)?.best??0
      target.total+=group.tests.length
    }
    // Entirely independent exercises (e.g. PrairieLearn practice) show a
    // personal total in the navigation, never in the public test denominator.
    supplemental.passed+=local.passed
    supplemental.total+=local.total
    labs[id]=counts.total?counts:local
    passed+=counts.passed
    total+=counts.total
  }
  return {passed,total,labs,supplemental}
}
type C = Context<Env>
type User = {owner:string,label:string}

export function berkeley(session:(c:C)=>Promise<User|null>, digest:(s:string)=>Promise<string>, random:()=>string, course:Course='61a') {
  const {table,prefix,name,items}=catalog[course]
  const systems=course==='csapp'||course==='61c'||course==='6s081'
  const systemVersions=Object.values(items).filter(item=>!item.mode).map(item=>item.courseVersion)
  const api=new Hono<Env>()
  const github=async (c:C)=>{
    const user=await session(c)
    if(user?.owner.startsWith('github:')) return user
  }
  const cli=async (c:C)=>{
    const token=c.req.header('Authorization')?.match(/^Bearer (m[abcos]_[a-f0-9]{64})$/)?.[1]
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
  if(course==='csapp')api.post('/record',async c=>{
    const user=await github(c)
    if(!user || c.req.header('Authorization'))return c.json({error:'请在网页用 GitHub 登录后登记。'},403)
    const body=await c.req.json<Record<string,unknown>>().catch(()=>null)
    const flags=body?.checks
    const previous=body?.previous
    if(body?.hw!=='csapp-attacklab'||body.version!==manual.courseVersion||
        typeof previous!=='number'||!Number.isSafeInteger(previous)||previous<0||
        !Array.isArray(flags)||flags.length!==manual.course.q1.tests.length||!flags.every(x=>typeof x==='boolean')){
      return c.json({error:'请核对个人记录的阶段数和版本。'},400)
    }
    // Append a personal snapshot, with an atomic stale-tab guard. Corrections use
    // the latest snapshot, not a best score or a union of earlier checkmarks.
    const saved=await c.env.DB.prepare(`INSERT INTO attempts(owner,version,problem,checks,passed,total)
      SELECT ?,?,'q1',?,?,? WHERE COALESCE((SELECT max(id) FROM attempts WHERE owner=? AND version=?),0)=?
      RETURNING id`).bind(user.owner,manual.courseVersion,JSON.stringify(flags),flags.filter(Boolean).length,
        flags.length,user.owner,manual.courseVersion,previous).first<number>('id')
    if(!saved)return c.json({error:'记录已在其他页面更新，请刷新后重新登记。'},409)
    return c.json({ok:true,id:saved})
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
    if(!browser&&hw.mode==='manual')return c.json({error:'个人记录仅限网页查看。'},403)
    const base={label:user?.label??null,version}
    if(!owner)return c.json({...base,scores:[],history:[],active:false,
      ...(systems?{progress:progress(items,[])}:{})})
    const db=c.env.DB
    const before=systems ? Number(c.req.query('before')??Number.MAX_SAFE_INTEGER) : Number.MAX_SAFE_INTEGER
    if(!Number.isSafeInteger(before)||before<=0)return c.json({error:'无效的提交编号'},400)
    const [scores,history,active,totals,latest,personal]=await db.batch<Record<string,unknown>>([
      db.prepare('SELECT problem,max(passed) AS best,count(*) AS attempts FROM attempts WHERE owner=? AND version=? GROUP BY problem').bind(owner,version),
      db.prepare('SELECT id,problem,passed,total,checks,created FROM attempts WHERE owner=? AND version=? AND id<? ORDER BY id DESC LIMIT 40').bind(owner,version,before),
      db.prepare(`SELECT expires FROM ${table} WHERE owner=? AND expires>unixepoch()`).bind(owner),
      ...(systems?[db.prepare(`SELECT version,problem,max(passed) AS best FROM attempts
        WHERE owner=? AND version IN (${systemVersions.map(()=>'?').join(',')}) GROUP BY version,problem`)
        .bind(owner,...systemVersions),
        db.prepare(`SELECT id,problem,passed,total,checks,created FROM attempts WHERE id IN
          (SELECT max(id) FROM attempts WHERE owner=? AND version=? GROUP BY problem)`)
          .bind(owner,version)]:[]),
      ...(course==='csapp'&&browser?[db.prepare('SELECT passed FROM attempts WHERE owner=? AND version=? ORDER BY id DESC LIMIT 1')
        .bind(owner,manual.courseVersion)]:[])
    ])
    const current=Number(personal?.results[0]?.passed??0)
    const stats=hw.mode==='manual'?scores.results.map(row=>({...row,best:current})):scores.results
    return c.json({...base,scores:stats,history:history.results,active:!!active.results.length,
      ...(totals?{progress:progress(items,totals.results as Best[],current),latest:latest.results}:{})})
  })
  api.post('/submit',async c=>{
    const owner=await cli(c)
    if(!owner)return unauthorized(c)
    const body=await c.req.json<Record<string,unknown>>().catch(()=>null)
    const hw=assignment(body?.hw,course)
    const track=body?.track
    const invalid=()=>c.json({error:'题号、版本或检查点与作业不一致，请检查作业包。'},400)
    if(!hw||hw.mode==='manual'||!body||(track!=='course'&&track!=='extra'))return invalid()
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
