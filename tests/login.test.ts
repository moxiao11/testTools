import { test } from 'node:test'
import assert from 'node:assert/strict'
import { DatabaseSync } from 'node:sqlite'
import { readFileSync, readdirSync } from 'node:fs'
import { createHash } from 'node:crypto'
import app from '../worker/index'

const origin = 'https://grades.example.org'
const sha = (s: string) => createHash('sha256').update(s).digest('base64url')

// Apply production migrations and exercise the HTTP handlers against SQLite.
function fixture() {
  const db = new DatabaseSync(':memory:')
  for (const file of readdirSync('migrations').filter(f=>f.endsWith('.sql')).sort()) {
    db.exec(readFileSync('migrations/'+file,'utf8'))
  }
  function prepare(sql: string, args: any[] = []): any {
    args=args.map(x=>x instanceof ArrayBuffer ? new Uint8Array(x):x)
    const stmt = db.prepare(sql)
    return {
      bind: (...values: any[]) => prepare(sql, values),
      first: (field?: string) => {
        const row = stmt.get(...args)
        return field ? row?.[field] : row
      },
      run: () => stmt.run(...args),
      all: () => ({results:stmt.all(...args)})
    }
  }
  const env = {
    DB: {prepare, batch: (stmts:any[])=>stmts.map(stmt=>stmt.all())},
    LIMIT: {limit:()=>({success:true})}, GITHUB_CLIENT_ID:'example-id', GITHUB_CLIENT_SECRET:'test-only'
  }
  function browser() {
    const cookies = new Map<string,string>()
    async function call(path: string, post = false) {
      const headers:Record<string,string> = {Cookie:Array.from(cookies,([k,v])=>k+'='+v).join('; ')}
      if (post) headers['Content-Type'] = 'application/json'
      const response = await app.request(origin + '/api/' + path, {headers,method:post?'POST':'GET'}, env)
      for (const cookie of response.headers.getSetCookie()) {
        const [key,value] = cookie.split(';')[0].split('=')
        if (value) cookies.set(key,value)
        else cookies.delete(key)
      }
      return response
    }
    const view = async () => (await call('dashboard?hw=hw2')).json() as Promise<any>
    return {call,view,cookies}
  }
  return {db,env,browser}
}

test('GitHub 未配置时隐藏登录，拒绝外部回跳和无效或已使用的 state', async t=>{
  const {db,env,browser} = fixture()
  t.after(()=>db.close())
  const {call,view} = browser()
  const fetch = t.mock.method(globalThis,'fetch', async()=>{throw new Error('network')})
  env.GITHUB_CLIENT_SECRET = ''
  assert.equal((await view()).github,false)
  assert.equal((await call('github?hw=//other.example')).headers.get('location'),'/?error=oauth')
  env.GITHUB_CLIENT_SECRET = 'test-only'
  assert.equal((await view()).github,true)
  const result = await call('github?hw=hw2&back=key')
  const state = new URL(result.headers.get('location')!).searchParams.get('state')
  assert.equal((await call('callback?code=x&state=no')).headers.get('location'),'/?hw=hw2&error=oauth#key')
  await call('callback?code=x&state='+state)
  assert.equal(fetch.mock.calls.length,0)
  assert.equal((await view()).label,null)
})

test('同一 GitHub 用户跨浏览器访问成绩，访客历史与密钥保持独立',async t=>{
  const {db,browser} = fixture()
  t.after(()=>db.close())
  const a = browser()
  await a.call('guest',true)
  await a.call('token',true)
  const sid = a.cookies.get('mg_session')!
  const guest = db.prepare('SELECT owner FROM sessions WHERE digest=?').get(sha(sid))!.owner
  const attempt = db.prepare("INSERT INTO attempts(owner,version,problem,checks,passed,total) VALUES(?,'hw2-efd456b-v1','init','[true,true,true,true]',4,4)")
  attempt.run(guest)
  let login = 'student'
  let id = 123
  let challenge = ''
  const fetch = t.mock.method(globalThis,'fetch',async(url:string,options:RequestInit)=>{
    assert.equal(options.redirect,'manual')
    if(url==='https://github.com/login/oauth/access_token'){
      const form = options.body as URLSearchParams
      assert.equal(form.get('client_secret'),'test-only')
      assert.equal(form.get('redirect_uri'),origin+'/api/callback')
      assert.equal(sha(form.get('code_verifier')!),challenge)
      return Response.json({access_token:'temporary'})
    }
    assert.equal(url,'https://api.github.com/user')
    assert.equal(new Headers(options.headers).get('Authorization'),'Bearer temporary')
    return Response.json({id,login})
  })
  async function signIn(client: ReturnType<typeof browser>, path='hw=hw2&back=key', target='/?hw=hw2#key'){
    const start = await client.call('github?'+path)
    const url = new URL(start.headers.get('location')!)
    assert.equal(url.origin,'https://github.com')
    assert.equal(url.searchParams.get('scope'),null)
    assert.equal(url.searchParams.get('code_challenge_method'),'S256')
    assert.equal(url.searchParams.get('redirect_uri'),origin+'/api/callback')
    assert.equal(url.searchParams.has('client_secret'),false)
    challenge=url.searchParams.get('code_challenge')!
    const complete=await client.call('callback?code=test&state='+url.searchParams.get('state'))
    assert.equal(complete.headers.get('location'),target)
    assert.equal(client.cookies.has('mg_state'),false)
    assert.match(complete.headers.getSetCookie().find(c=>c.startsWith('mg_session='))!, /Secure.*HttpOnly|HttpOnly.*Secure/i)
  }
  await signIn(a)
  await signIn(browser(),'back=blog','/api/blog/connect')
  await signIn(browser(),'back=editor','/api/blog/connect?mode=editor')
  assert.notEqual(a.cookies.get('mg_session'),sid)
  assert.equal((await a.view()).label,login)
  assert.equal((await a.view()).active,false)
  assert.equal((await a.view()).history.length,0)
  attempt.run('github:123')
  login = 'renamed'
  const b = browser()
  await signIn(b,'hw=cs61a-hw05&back=history','/?hw=cs61a-hw05#history')
  assert.equal((await b.view()).label,login)
  assert.equal((await b.view()).history.length,1)
  id = 456
  const other = browser()
  await signIn(other,'hw=cs61a-hw09&track=extra&back=history','/?hw=cs61a-hw09&track=extra#history')
  assert.equal((await other.view()).history.length,0)
  assert.equal(fetch.mock.calls.length,10)
  await a.call('logout',true)
  assert.equal((await a.view()).guest,true)
  assert.equal((await a.view()).active,true)
  assert.equal((await a.view()).history.length,1)
  await a.call('logout',true)
  assert.equal((await a.view()).label,null)
  assert.equal((await b.view()).label,login)
})

test('GitHub 请求失败或用户取消时保留当前访客和作业',async t=>{
  const {db,browser} = fixture()
  t.after(()=>db.close())
  const a = browser()
  await a.call('guest',true)
  t.mock.method(globalThis,'fetch',async()=>{throw new Error('network unavailable')})
  for (const result of ['error=access_denied','code=test']) {
    const start = await a.call('github?hw=hw3')
    const state = new URL(start.headers.get('location')!).searchParams.get('state')
    const callback = await a.call('callback?'+result+'&state='+state)
    assert.equal(callback.headers.get('location'),'/?hw=hw3&error=oauth')
    assert.equal((await a.view()).guest,true)
  }
})

test('加测登录回跳保留作业与加测入口，同名原题和加测分开保存',async t=>{
  const {db,browser,env} = fixture()
  t.after(()=>db.close())
  const user = browser()
  const start = await user.call('github?hw=hw2&track=extra&back=key')
  const state = new URL(start.headers.get('location')!).searchParams.get('state')
  const denied = await user.call('callback?error=access_denied&state='+state)
  assert.equal(denied.headers.get('location'),'/?hw=hw2&track=extra&error=oauth#key')
  await user.call('guest',true)
  const token = await (await user.call('token',true)).json() as {token:string}
  const headers = {'Authorization':'Bearer '+token.token,'Content-Type':'application/json'}
  const status = async (track:string)=> (await app.request(origin+'/api/status?hw=hw2&track='+track,{headers},env)).json() as Promise<any>
  const extra = await status('extra')
  const course = await status('course')
  const write = (body:object)=>app.request(origin+'/api/submit',{method:'POST',headers,body:JSON.stringify(body)},env)
  const payload = {hw:'hw2',problem:'nn_flatten',version:extra.version,track:'extra',
    values:[[[0,1,2,3]],[[0,1],[2,3]],[[0,1,2,3],[4,5,6,7]]]}
  assert.equal((await write({...payload,track:'course'})).status,400)
  assert.equal((await write({...payload,version:course.version})).status,400)
  assert.equal((await write(payload)).status,200)
  assert.equal((await write({...payload,values:[null,null,null]})).status,200)
  assert.equal((await status('extra')).scores[0].best,3)
  assert.equal((await status('course')).scores.length,0)
  assert.equal((await user.view()).history.length,0)
  const view = async (client: typeof user) => (await client.call('dashboard?hw=hw2&track=extra')).json() as Promise<any>
  const results = await view(user)
  assert.deepEqual(results.history.map((x:any)=>x.passed),[0,3])
  assert.equal((await view(browser())).history.length,0)
  const values = Array.from({length:course.problems.nn_flatten},()=>[1,0,0])
  assert.equal((await write({hw:'hw2',version:course.version,problem:'nn_flatten',values})).status,200)
  assert.equal((await user.view()).history.length,1)
  assert.deepEqual((await view(user)).history,results.history)
})

test('私有同步限制设备写入、Colab 读取、保留十版，隔离账号和访客',async t=>{
  const {db,env}=fixture()
  t.after(()=>db.close())
  for (const owner of ['github:1','github:2','guest:1']) {
    db.prepare('INSERT INTO sessions VALUES (?,?,?,unixepoch()+600)').run(sha(owner),owner,'test')
  }
  const session=(route:string, owner='github:1', data?:object)=>app.request(origin+'/api/'+route,{
    method:data?'POST':'GET',body:data?JSON.stringify(data):undefined,
    headers:{Cookie:'mg_session='+owner,'Content-Type':'application/json'}
  },env)
  const json=async (r:Promise<Response>)=>(await r).json() as Promise<any>
  const key=async (owner:string,readSource=true)=>(await json(session('token',owner,{readSource}))).token
  const device='source/hw0/device'
  const issue={action:'issue'}
  const get=(token:string,hw='hw0')=>app.request(origin+'/api/source/'+hw,{headers:{Authorization:'Bearer '+token}},env)
  const put=(token:string,seq=0,hw='hw0',size=10000)=>{
    const buf=Buffer.alloc(size,seq)
    buf.writeUInt32LE(0x04034b50)
    return app.request(origin+'/api/source/'+hw,{method:'PUT',body:buf,headers:{
      Authorization:'Bearer '+token,'Content-Type':'application/zip','X-Source-SHA256':createHash('sha256').update(buf).digest('hex')
    }},env)
  }
  assert.equal((await session(device,'guest:1',issue)).status,403)
  assert.equal((await get(await key('guest:1'))).status,401)
  const upload=(await json(session(device,'github:1',issue))).key
  assert.equal((await get(upload)).status,401)
  assert.equal((await get(await key('github:1',false))).status,401)
  const read=await key('github:1')
  assert.equal((await put(read)).status,401)
  assert.equal((await put(upload,0,'hw0',262145)).status,413)
  assert.equal((await put(upload,0,'hw5')).status,403)
  assert.equal((await get(read,'hw5')).status,404)
  for(let i=0;i<12;i++)assert.equal((await put(upload,i)).status,200)
  const history=()=>json(session('source/hw0/history'))
  const {versions}=await history()
  assert.equal(versions.length,10)
  assert.equal((await json(put(upload,11))).id,versions[0].id)
  assert.equal((await get(read,'hw1')).status,404)
  assert.equal((await get(await key('github:2'))).status,404)
  const chosen=versions[2].id
  assert.equal((await session('source/hw0/download/'+chosen,'github:2')).status,404)
  assert.equal((await session('source/hw0/select','github:2',{id:chosen})).status,404)
  assert.equal((await session('source/hw0/select','github:1',{id:chosen})).status,200)
  const response=await get(read)
  assert.equal(new Uint8Array(await response.arrayBuffer())[44],9)
  assert.match(response.headers.get('cache-control')!,/no-store/)
  await put(upload,12)
  assert.equal((await history()).pin,null)
  assert.equal(new Uint8Array(await (await get(read)).arrayBuffer())[44],12)
  await session(device,'github:1',{action:'revoke'})
  assert.equal((await put(upload)).status,401)
  await session('revoke','github:1',{})
  assert.equal((await get(read)).status,401)
})

test('CS61A 命令行按题保存，独立于加测、CMU、访客和其他 GitHub 账号',async t=>{
  const {db,env}=fixture()
  t.after(()=>db.close())
  const {assignments}=await import('../worker/cs61a')
  for(const user of ['guest:1','github:1','github:2']){
    db.prepare('INSERT INTO sessions VALUES (?,?,?,unixepoch()+600)').run(sha(user),user,'test')
  }
  const call=(route:string, auth:string, body?:object)=>app.request(origin+'/api/'+route,{
    method:body?'POST':'GET',body:body?JSON.stringify(body):undefined,
    headers:{...(auth.includes(':')?{Cookie:'mg_session='+auth}:{Authorization:'Bearer '+auth}),'Content-Type':'application/json'}
  },env)
  const issue=(user:string)=>call('61a/key',user,{action:'issue'})
  const get=async(r:Promise<Response>)=>(await r).json() as Promise<any>
  assert.equal((await issue('guest:1')).status,403)
  const key=(await get(issue('github:1'))).key
  const post=(body:object)=>call('61a/submit',key,body)
  const status='61a/status?hw=cs61a-hw01'
  const view=(auth=key,extra=false)=>get(call(status+(extra?'&track=extra':''),auth))
  assert.equal((await call('source/hw0',key)).status,401)
  assert.equal((await call('status?hw=hw0',key)).status,401)
  const labs=Object.keys(assignments).filter(k=>k.startsWith('cs61a-lab'))
  assert.equal(labs.length,12)
  assert.equal(Object.values(assignments).filter(a=>a.directory).length,6)
  assert.deepEqual(Object.keys(assignments['cs61a-hog-contest'].course),['q1'])
  assert.ok(assignments['cs61a-ants'].course.q8a)
  for(const id of ['cs61a-animator','cs61a-animator-ts']) {
    assert.equal(Object.keys(assignments[id].course).length,12)
    assert.equal(assignments[id].course.q13,undefined)
  }
  assert.equal(new Set(Object.values(assignments).map(g=>g.courseVersion)).size,27)
  assert.equal(new Set(Object.values(assignments).map(g=>g.extraVersion).filter(Boolean)).size,26)
  assert.deepEqual(Object.keys(assignments['cs61a-lab02'].course),['q1','q2','q3','q4','q5','q8'])
  for(const [hw,entry] of Object.entries(assignments)){
    const results=Object.fromEntries(Object.entries(entry.course).map(([q,g])=>[q,g.tests.map(()=>true)]))
    const data={hw,track:'course',version:entry.courseVersion,results}
    assert.equal((await post({...data,results:{...results,q100:[true]}})).status,400)
    assert.equal((await post({...data,results:{q1:[1]}})).status,400)
    assert.equal((await post(data)).status,200)
    const grades=await get(call('61a/status?hw='+hw,key))
    assert.equal(grades.history.length,Object.keys(results).length)
    if (hw === 'cs61a-hog-contest') {
      assert.equal(entry.extra,undefined)
      assert.equal((await call('61a/status?hw='+hw+'&track=extra',key)).status,404)
      assert.equal((await post({...data,version:assignments['cs61a-hw01'].courseVersion})).status,400)
      continue
    }
    const extra=entry.extra!
    assert.ok(entry.extraVersion && entry.extraVersion!==entry.courseVersion)
    assert.ok(Object.keys(extra).length)
    if (hw.startsWith('cs61a-lab')) {
      assert.deepEqual(Object.keys(extra), Object.keys(entry.course).filter(q=>!entry.course[q].interactive))
    }
    if (hw.startsWith('cs61a-animator')) assert.equal(Object.keys(extra).length,8)
    const outcomes=Object.fromEntries(Object.entries(extra).map(([q,g])=>{
      assert.equal(g.labels?.length,g.tests.length)
      assert.equal(g.optional,entry.course[q].optional)
      assert.ok(g.tests.length >= (hw.startsWith('cs61a-hw') ? 20 : 2))
      assert.equal(new Set(g.labels).size,g.tests.length)
      return [q,g.tests.map((_,i)=>i%2===0)]
    }))
    const more={hw,track:'extra',version:entry.extraVersion,results:outcomes}
    assert.ok(Buffer.byteLength(JSON.stringify(more)) < 8192)
    assert.equal((await post(more)).status,200)
    const page=await get(call('61a/status?hw='+hw+'&track=extra',key))
    assert.equal(page.history.length,Object.keys(outcomes).length)
    assert.deepEqual((await get(call('61a/status?hw='+hw,key))).history,grades.history)
    assert.ok(page.history.every((r:{id:number})=>!grades.history.some((g:{id:number})=>g.id===r.id)))
    for(const row of page.history){
      assert.deepEqual(JSON.parse(row.checks),outcomes[row.problem])
      assert.equal(row.total,outcomes[row.problem].length)
      assert.equal(row.passed,Math.ceil(row.total/2))
    }
    const q=Object.keys(extra)[0]
    assert.equal((await post({...more,results:{[q]:[true]}})).status,400)
    assert.equal((await post({...more,version:entry.courseVersion})).status,400)
  }
  const hw='cs61a-hw01', entry=assignments[hw]
  const record={hw,track:'course',version:entry.courseVersion,results:{q1:[false,true]}}
  assert.equal((await post(record)).status,200)
  assert.equal((await post({...record,track:'extra'})).status,400)
  assert.equal((await post({...record,track:'extra',version:entry.extraVersion})).status,400)
  db.prepare('INSERT INTO attempts(owner,version,problem,checks,passed,total) VALUES (?,?,?,?,?,?)')
    .run('github:1','cs61a-fa26-hw01-extra-f4f14fcdcc28','q1','[true,false]',1,2)
  assert.equal((await get(call(status+'&track=extra&legacy=1',key))).history[0].total,2)
  const data=await view('github:1')
  assert.equal(data.history.length,5)
  assert.equal(data.scores.find((x:any)=>x.problem==='q1').best,2)
  assert.equal((await view(key,true)).history.length,4)
  assert.equal((await view('github:2')).history.length,0)
  assert.equal((await view('guest:1')).history.length,0)
  await issue('github:1')
  assert.equal((await post(record)).status,401)
  await call('61a/key','github:1',{action:'revoke'})
  assert.equal((await view('github:1')).active,false)
})

test('博客进度只读，隔离账号、访客、密钥与过期会话', async t=>{
  const {env,db,browser}=fixture()
  t.after(()=>db.close())
  const blog='https://moxiao11.github.io'
  const client=browser()
  const read=(key:string,source=blog,method='GET')=>app.request(origin+'/api/blog/progress',{
    method,headers:{Origin:source,Authorization:'Bearer '+key}
  },env)
  const preflight=await read('',blog,'OPTIONS')
  assert.equal(preflight.status,204)
  assert.equal(preflight.headers.get('Access-Control-Allow-Origin'),blog)
  assert.equal((await read('','https://unrelated.example','OPTIONS')).status,403)
  const landing=await client.call('blog/connect')
  assert.match(landing.headers.get('Content-Security-Policy')!,/frame-ancestors 'none'/)
  assert.match(await landing.text(),/github\?back=blog/)
  assert.equal((await client.call('blog/grant',true)).status,403)
  await client.call('guest',true)
  assert.equal((await client.call('blog/grant',true)).status,403)
  const sid=client.cookies.get('mg_session')!
  db.prepare("UPDATE sessions SET owner='github:2',label='<script>bad</script>' WHERE digest=?").run(sha(sid))
  const prompt=await (await client.call('blog/connect')).text()
  assert.match(prompt,/允许查看进度/)
  assert.doesNotMatch(prompt,/<script>bad/)
  const grant=async()=>((await (await client.call('blog/grant',true)).json()) as any).key
  const key=await grant()
  assert.match(key,/^mp_[a-f0-9]{64}$/)
  assert.equal((await read(key,'https://other.github.io')).status,403)
  assert.equal((await read(sid)).status,401)
  assert.equal((await read('ma_'+key.slice(3))).status,401)
  assert.equal((await read(key)).headers.get('Cache-Control'),'no-store')
  const report=async()=>await (await read(key)).json() as any
  const empty=await report()
  assert.deepEqual(empty,{groups:{cmu:{done:0,total:5},homework:{done:0,total:9},
    lab:{done:0,total:12},project:{done:0,total:4}},last:null,next:'cs61a-lab00'})
  const { assignments }=await import('../worker/cs61a')
  const { version,problems }=await import('../worker/grade')
  const record=db.prepare('INSERT INTO attempts(owner,version,problem,checks,passed,total) VALUES(?,?,?, ?,?,?)')
  for(const [id,n] of Object.entries(problems))record.run('github:2',version,id,'[]',n,n)
  const pass=(id:string,owner='github:2')=>{
    const item=assignments['cs61a-'+id]
    for(const [name,q] of Object.entries(item.course)){
      if(!q.optional)record.run(owner,item.courseVersion,name,'[]',q.tests.length,q.tests.length)
    }
  }
  pass('animator')
  pass('animator-ts')
  pass('hw02')
  pass('lab01','github:3')
  record.run('github:2',assignments['cs61a-hw01'].courseVersion,'q1','[]',0,2)
  pass('hog-contest')
  record.run('github:2',assignments['cs61a-hw01'].extraVersion!,'q1','[]',3,3)
  const state=await report()
  assert.deepEqual(state.groups,{cmu:{done:1,total:5},homework:{done:1,total:9},
    lab:{done:0,total:12},project:{done:1,total:4}})
  assert.equal(state.last.id,'cs61a-hw01')
  assert.equal(state.next,'cs61a-hw01')
  assert.doesNotMatch(JSON.stringify(state),/github:|checks|session|digest/)
  assert.equal((await read(key,blog,'DELETE')).status,204)
  assert.equal((await read(key)).status,401)
  const expired=await grant()
  db.prepare('UPDATE blog_progress SET expires=0').run()
  assert.equal((await read(expired)).status,401)
  const signedOut=await grant()
  await client.call('logout',true)
  assert.equal((await read(signedOut)).status,401)
  assert.equal(db.prepare('SELECT count(*) n FROM blog_progress').get()!.n,0)
})

test('手记写入只授权作者的 GitHub ID，独立于测评与访客身份', async t=>{
  const {db,env,browser}=fixture()
  t.after(()=>db.close())
  const blog='https://moxiao11.github.io'
  const client=browser()
  const endpoint=origin+'/api/blog/'
  const grant=(target=origin)=>app.request(endpoint+'editor',{method:'POST',headers:{
    Cookie:'mg_session='+client.cookies.get('mg_session'),Origin:target,'Content-Type':'application/json'
  },body:'{}'},env)
  const request=(path:string,method:string,key='',body?:unknown,source=blog)=>app.request(endpoint+path,{
    method,headers:{Origin:source,Authorization:'Bearer '+key,'Content-Type':'application/json'},
    body:body?JSON.stringify(body):undefined
  },env)
  const data=async()=>await (await request('desk','GET')).json() as any
  const page=await client.call('blog/connect?mode=editor')
  assert.match(await page.text(),/github\?back=editor/)
  assert.equal((await grant()).status,403)
  await client.call('guest',true)
  assert.equal((await grant()).status,403)
  const sid=client.cookies.get('mg_session')!
  const setOwner=db.prepare("UPDATE sessions SET owner=?,label=? WHERE digest=?")
  setOwner.run('github:123','moxiao11',sha(sid))
  assert.equal((await grant()).status,403)
  assert.match(await (await client.call('blog/connect?mode=editor')).text(),/没有发布权限/)
  setOwner.run('github:189448188','renamed',sha(sid))
  assert.match(await (await client.call('blog/connect?mode=editor')).text(),/进入编辑模式/)
  assert.equal((await grant(blog)).status,403)
  const issue=async()=>((await (await grant()).json()) as any).key
  const key=await issue()
  assert.match(key,/^mw_[a-f0-9]{64}$/)
  assert.equal((await request('editor','GET',key)).status,204)
  assert.equal((await request('progress','GET',key)).status,401)
  assert.equal((await request('desk','OPTIONS')).status,204)
  assert.equal((await request('desk','OPTIONS','','','https://attacker.invalid')).status,403)
  const readKey=((await (await client.call('blog/grant',true)).json()) as any).key
  const note={action:'create',text:'给未来的自己。',mood:'晴',requestId:crypto.randomUUID()}
  const write=(body:any)=>request('desk','PATCH',key,body)
  for(const bad of ['',sid,readKey]) assert.equal((await request('desk','PATCH',bad,note)).status,401)
  assert.equal((await request('desk','PATCH',key,note,'https://other.github.io')).status,403)
  assert.equal((await write({...note,text:'   '})).status,400)
  assert.equal((await write({...note,photo:'not a photo'})).status,400)
  const sample=Buffer.from('UklGRiIAAABXRUJQVlA4IBYAAAAwAQCdASoBAAEADsD+JaQAA3AAAAAA','base64')
  Object.assign(note,{photo:sample.toString('base64')})
  assert.equal((await write(note)).status,200)
  assert.equal((await write(note)).status,200)
  let current=await data()
  assert.equal(current.notes.length,1)
  assert.equal(current.notes[0].text,note.text)
  assert.doesNotMatch(JSON.stringify(current),/request_id|github:|mw_|digest/)
  const id=current.notes[0].id
  const edit={action:'edit',id,text:'再写一条',revision:1}
  assert.equal((await write(edit)).status,200)
  const photo=await request('photo/'+id,'GET')
  assert.equal(photo.headers.get('content-type'),'image/webp')
  assert.deepEqual(Buffer.from(await photo.arrayBuffer()),sample)
  assert.equal((await write(edit)).status,409)
  assert.equal((await write({action:'delete',id,revision:1})).status,409)
  assert.equal((await write({action:'delete',id,revision:2})).status,200)
  assert.equal((await data()).notes.length,0)
  assert.equal((await request('photo/'+id,'GET')).status,404)
  const now=(link:string)=>({action:'now',revision:0,items:[{title:'读书',link}]})
  for(const bad of ['javascript:alert(1)','//other.example','/\\evil.com','https://name:password@host']) {
    assert.equal((await write(now(bad))).status,400)
  }
  assert.equal((await write(now('/courses/index.html'))).status,200)
  assert.equal((await write(now(''))).status,409)
  assert.deepEqual((await data()).now,now('/courses/index.html').items)
  for(let i=0;i<4;i++)await write({...note,requestId:crypto.randomUUID(),text:String(i)})
  const home=await (await request('desk?home=1','GET')).json() as any
  assert.deepEqual(home.notes.map((n:any)=>n.text),['3','2','1'])
  assert.equal((await data()).notes.length,4)
  setOwner.run('github:123','moxiao11',sha(sid))
  assert.equal((await write(edit)).status,401)
  setOwner.run('github:189448188','moxiao11',sha(sid))
  assert.equal((await request('editor','DELETE',key)).status,204)
  assert.equal((await write(note)).status,401)
  const expired=await issue()
  db.exec('UPDATE blog_editors SET expires=0')
  assert.equal((await request('editor','GET',expired)).status,401)
  const signedOut=await issue()
  await client.call('logout',true)
  assert.equal((await request('editor','GET',signedOut)).status,401)
  assert.equal(db.prepare('SELECT count(*) n FROM blog_editors').get()!.n,0)
})

test('CS 61B 按课程、轨道、版本与账号隔离，旧博客授权不扩权', async t => {
  const {db,env}=fixture()
  t.after(()=>db.close())
  const {javaAssignments}=await import('../worker/cs61a')
  for (const user of ['guest:1','github:1','github:2'])
    db.prepare('INSERT INTO sessions VALUES (?,?,?,unixepoch()+600)').run(sha(user),user,'test')
  const call=(path:string,auth:string,body?:object)=>app.request(origin+'/api/'+path,{
    method:body?'POST':'GET',body:body?JSON.stringify(body):undefined,
    headers:{...(auth.includes(':')?{Cookie:'mg_session='+auth}:{Authorization:'Bearer '+auth}),
      'Content-Type':'application/json',Origin:path==='blog/progress'?'https://moxiao11.github.io':origin}
  },env)
  const get=async(r:Promise<Response>)=>(await r).json() as Promise<any>
  const issue=(course:string)=>get(call(course+'/key','github:1',{action:'issue'}))
  assert.equal((await call('61b/key','guest:1',{action:'issue'})).status,403)
  const a=(await issue('61a')).key, b=(await issue('61b')).key
  assert.match(b,/^mb_[0-9a-f]{64}$/)
  const status='61b/status?hw=cs61b-hw01'
  assert.equal((await call(status,a)).status,401)
  assert.equal((await call('61a/status?hw=cs61a-hw01',b)).status,401)
  assert.equal((await call('61a/status?hw=cs61b-hw01',a)).status,404)
  assert.equal((await call('61b/status?hw=cs61a-hw01',b)).status,404)
  assert.equal((await call('source/hw0',b)).status,401)
  const post=(body:object)=>call('61b/submit',b,body)
  assert.equal(Object.keys(javaAssignments).length,22)
  const versions=new Set<string>()
  for(const [hw,item] of Object.entries(javaAssignments)) {
    for(const track of ['course','extra'] as const) {
      const version=track==='course'?item.courseVersion:item.extraVersion!
      assert(!versions.has(version))
      versions.add(version)
      const results=Object.fromEntries(Object.entries(item[track]!).map(([q,g])=>[q,g.tests.map(()=>true)]))
      const body={hw,track,version,results}
      assert.equal((await post({...body,version:'outdated'})).status,400)
      assert.equal((await post({...body,results:{q1:[1]}})).status,400)
      assert.equal((await post(body)).status,200)
      const page=await get(call('61b/status?hw='+hw+'&track='+track,b))
      assert.equal(page.history.length,Object.keys(results).length)
      assert(page.scores.every((s:any)=>s.best===results[s.problem].length))
    }
  }
  const item=javaAssignments['cs61b-hw01']
  await post({hw:'cs61b-hw01',track:'course',version:item.courseVersion,results:{q1:[false,false]}})
  const state=await get(call(status,'github:1'))
  assert.equal(state.scores[0].best,2)
  assert.equal(state.history[0].passed,0)
  assert.deepEqual((await get(call(status,'github:2'))).scores,[])
  for(const optIn of [false,true]) {
    const grant=await get(call('blog/grant','github:1',{cs61b:optIn}))
    const summary=await get(call('blog/progress',grant.key))
    assert.deepEqual(summary.groups.cs61b,optIn?{done:21,total:21}:undefined)
    assert.equal(summary.last?.id,optIn?'cs61b-hw01':undefined)
  }
  await call('61b/key','github:1',{action:'revoke'})
  assert.equal((await call(status,b)).status,401)
  assert.equal((await call('61a/status?hw=cs61a-hw01',a)).status,200)
})

test('公开歌单只读，发布和移除要求有效作者会话，授权信息不进入音频库', async t=>{
  const {env,db}=fixture()
  t.after(()=>db.close())
  const log: Request[]=[]
  const bindings={...env, MUSIC:{getByName:()=>({fetch:(req:Request)=>{
    log.push(req)
    return Response.json({songs:[]})
  }})}}
  const headers={Origin:'https://moxiao11.github.io','Content-Type':'audio/mpeg','Content-Length':'512'}
  const call=(method:string,h:Record<string,string>={})=>app.request(origin+'/api/blog/music'+(method==='DELETE'?'/example':''),{method,headers:{...headers,...h}},bindings)
  assert.equal((await call('GET')).status,200)
  assert.equal((await call('PATCH')).status,401)
  assert.equal((await call('DELETE')).status,401)
  assert.equal((await call('PATCH',{Origin:'https://example.com'})).status,403)
  const key='mw_'+'a'.repeat(64), credentials={Authorization:'Bearer '+key}
  db.exec("INSERT INTO sessions VALUES ('music-test','github:123','guest',unixepoch()+300)")
  db.prepare("INSERT INTO blog_editors VALUES (?,'music-test',unixepoch()+300)").run(sha(key))
  assert.equal((await call('PATCH',credentials)).status,401)
  db.exec("UPDATE sessions SET owner='github:189448188' WHERE digest='music-test'")
  assert.equal((await call('PATCH',{...credentials,'Content-Length':'50000000'})).status,413)
  assert.equal((await call('PATCH',{...credentials,'Content-Type':'text/html'})).status,415)
  assert.equal((await call('PATCH',credentials)).status,200)
  assert.equal((await call('DELETE',credentials)).status,200)
  assert.equal(log.length,3)
  for(const req of log)assert.equal(req.headers.get('Authorization'),null)
  db.exec("DELETE FROM sessions WHERE digest='music-test'")
  assert.equal((await call('DELETE',credentials)).status,401)
})

test('CS:APP 逐题保存本次检查点，跨实验汇总单次最佳，单独授权与撤销', async t => {
  const {db,env}=fixture()
  t.after(()=>db.close())
  const {systemAssignments}=await import('../worker/cs61a')
  for (const owner of ['guest:1','github:1','github:2'])
    db.prepare('INSERT INTO sessions VALUES (?,?,?,unixepoch()+600)').run(sha(owner),owner,'student')
  const call=(path:string,auth:string,body?:object)=>app.request(origin+'/api/'+path,{
    method:body?'POST':'GET',body:body?JSON.stringify(body):undefined,
    headers:{...(auth.includes(':')?{Cookie:'mg_session='+auth}:{Authorization:'Bearer '+auth}),
      'Content-Type':'application/json',Origin:path==='blog/progress'?'https://moxiao11.github.io':origin}
  },env)
  const get=async(r:Promise<Response>)=>{
    const response=await r
    assert.equal(response.status,200)
    return response.json() as Promise<any>
  }
  const issue=async(course:string)=>(await get(call(course+'/key','github:1',{action:'issue'}))).key
  assert.equal((await call('csapp/key','guest:1',{action:'issue'})).status,403)
  const key=await issue('csapp'), b=await issue('61b'), a=await issue('61a')
  assert.match(key,/^ms_[0-9a-f]{64}$/)
  const status='csapp/status?hw=csapp-datalab'
  for(const other of [a,b]) assert.equal((await call(status,other)).status,401)
  assert.equal((await call('61a/status?hw=cs61a-hw01',key)).status,401)
  assert.equal((await call('61b/status?hw=csapp-datalab',b)).status,404)
  assert.equal((await call('csapp/status?hw=cs61b-hw01',key)).status,404)
  assert.equal((await call(status+'&track=extra',key)).status,404)
  assert.equal((await call('source/hw0',key)).status,401)
  const post=(body:object)=>call('csapp/submit',key,body)
  const hw='csapp-datalab', version=systemAssignments[hw].courseVersion
  const base={hw,version,track:'course'}
  const first=[true,false,true], second=[false,true,false]
  for (const results of [{},{q1:[true]},{q3:first},{q2:[1,0,0]},{q2:first,q1:[]},{constructor:first}])
    assert.equal((await post({...base,results})).status,400)
  for (const change of [{hw:'cs61b-hw01'},{track:'extra'},{version:'old'}])
    assert.equal((await post({...base,...change,results:{q2:first}})).status,400)
  assert.equal((await get(call(status,key))).history.length,0)
  for (const q2 of [first,second]) await get(post({...base,results:{q2}}))
  const partial=await get(call(status,'github:1'))
  assert.equal(partial.scores[0].best,2)
  assert.equal(partial.scores[0].attempts,2)
  assert.deepEqual(JSON.parse(partial.history[0].checks),second)
  assert.equal(partial.history[1].passed,2)
  assert.deepEqual(partial.progress.labs[hw],{passed:2,total:13})
  assert.equal(partial.progress.passed,2)
  assert.equal((await get(call(status,'github:2'))).progress.passed,0)
  assert.equal(Object.values(systemAssignments).filter(item=>item.mode!=='archive').length,9)
  const manual='csapp-attacklab', personalStatus='csapp/status?hw='+manual
  const payload={hw:manual,version:systemAssignments[manual].courseVersion,
                 checks:[true,true,false,true,true],previous:0}
  assert.equal((await call(personalStatus,key)).status,403)
  assert.equal((await call('csapp/record',key,payload)).status,403)
  assert.equal((await call('csapp/record','guest:1',payload)).status,403)
  assert.equal((await post({...payload,track:'course',results:{q1:payload.checks}})).status,400)
  for(const fields of [{hw:'csapp-bounds'},{checks:[true]},{checks:[1,true,true,false,true]},
                       {previous:-2},{version:'outdated'}]){
    assert.equal((await call('csapp/record','github:1',{...payload,...fields})).status,400)
  }
  const saved=await get(call('csapp/record','github:1',payload))
  assert.equal((await call('csapp/record','github:1',payload)).status,409)
  const corrected={...payload,previous:saved.id,checks:[true,false,false,false,false]}
  await get(call('csapp/record','github:1',corrected))
  const personal=await get(call(personalStatus,'github:1'))
  assert.equal(personal.history.length,2)
  assert.equal(personal.history[0].passed,1)
  assert.equal(personal.history[1].passed,4)
  assert.deepEqual(personal.progress.labs[manual],{passed:1,total:5})
  assert.deepEqual(JSON.parse(personal.latest[0].checks),corrected.checks)
  assert.equal(personal.progress.passed,2)
  assert.deepEqual((await get(call(personalStatus,'github:2'))).history,[])
  assert.equal((await get(call(status,key))).progress.labs[manual].passed,0)
  assert.equal(personal.progress.labs['csapp-bounds'],undefined)
  let total=0
  for(const [hw,item] of Object.entries(systemAssignments)){
    if(item.mode==='manual')continue
    const results=Object.fromEntries(Object.entries(item.course).map(([q,g])=>{
      assert.equal(g.labels?.length,g.tests.length)
      assert.equal(new Set(g.tests).size,g.tests.length)
      if(!g.optional && !item.mode)total+=g.tests.length
      return [q,g.tests.map(()=>true)]
    }))
    const submitted=await get(post({...base,hw,version:item.courseVersion,results}))
    assert.equal(submitted.recorded,Object.keys(results).length)
    const page=await get(call('csapp/status?hw='+hw,key))
    assert.equal(page.progress.passed,total)
    assert(page.scores.every((s:any)=>s.best===results[s.problem].length))
  }
  assert.equal(total,71)
  const completed=await get(call(status,'github:1'))
  assert.deepEqual(completed.progress.supplemental,{passed:11,total:11})
  assert.deepEqual(completed.progress.labs[manual],{passed:1,total:5})
  assert.deepEqual(completed.progress.labs['csapp-malloclab'],{passed:2,total:2})
  assert.deepEqual(completed.progress.labs['csapp-perflab'],{passed:2,total:2})
  assert.deepEqual(completed.progress.labs['csapp-archlab'],{passed:11,total:11})
  // A personal entry cannot change blog totals or the "last submitted" link.
  await get(call('csapp/record','github:1',{...payload,previous:personal.latest[0].id}))
  const summary=await get(call(status,key))
  assert.equal(summary.progress.total,total)
  assert.equal(summary.progress.passed,total)
  for (const optIn of [false,true]){
    const consent=optIn?{csapp:true}:{cs61b:true}
    const grant=await get(call('blog/grant','github:1',consent))
    const view=await get(call('blog/progress',grant.key))
    assert.deepEqual(view.groups.csapp,optIn?{done:8,total:8}:undefined)
    assert.equal(view.last?.id,optIn?'csapp-proxylab':undefined)
    assert.equal(!!view.groups.cs61b,!optIn)
    assert(!('scores' in view))
  }
  for(let i=0;i<41;i++)await get(post({...base,results:{q2:second}}))
  const recent=await get(call(status,key))
  assert.equal(recent.history.length,40)
  assert(recent.history.every((r:any)=>r.problem==='q2'))
  assert.equal(recent.latest.find((r:any)=>r.problem==='q1').passed,10)
  const before=recent.history.at(-1).id
  const older=await get(call(status+'&before='+before,key))
  assert.equal(older.history.length,5)
  assert(older.history.every((r:any)=>r.id<before))
  assert.equal(older.progress.passed,total)
  assert.deepEqual((await get(call(status+'&before='+before,'github:2'))).history,[])
  assert.equal((await call(status+'&before=NaN',key)).status,400)
  await call('csapp/key','github:1',{action:'revoke'})
  assert.equal((await call(status,key)).status,401)
  assert.equal((await call('61b/status?hw=cs61b-hw01',b)).status,200)
  assert.equal((await get(call(status,await issue('csapp')))).progress.passed,total)
})

test('CS 61C 与 6.S081 按课程和账号分开保存，旧授权不读新课，自测不加到公开测评',async t=>{
  const {db,env}=fixture()
  t.after(()=>db.close())
  const {architectureAssignments,osAssignments}=await import('../worker/cs61a')
  const account='github:student'
  for (const owner of [account,'github:other','guest:visitor'])
    db.prepare('INSERT INTO sessions VALUES (?,?,?,unixepoch()+600)').run(sha(owner),owner,'student')
  const call=(path:string,auth:string,body?:object)=>app.request(origin+'/api/'+path,{
    method:body?'POST':'GET',body:body?JSON.stringify(body):undefined,
    headers:{...(auth.includes(':')?{Cookie:'mg_session='+auth}:{Authorization:'Bearer '+auth}),
      'Content-Type':'application/json',Origin:path==='blog/progress'?'https://moxiao11.github.io':origin}
  },env)
  const get=async(r:Promise<Response>)=>{
    const response=await r
    assert.equal(response.status,200)
    return response.json() as Promise<any>
  }
  const issue=async(course:string)=>(await get(call(course+'/key',account,{action:'issue'}))).key
  const old=(await get(call('blog/grant',account,{csapp:true,cs61b:true}))).key
  const mc=await issue('61c'),mo=await issue('6s081')
  assert.match(mc,/^mc_[a-f0-9]{64}$/)
  assert.match(mo,/^mo_[a-f0-9]{64}$/)
  assert.equal(Object.keys(architectureAssignments).length,22)
  assert.equal(Object.keys(osAssignments).length,10)
  const cs='61c/status?hw=cs61c-hw01',mit='6s081/status?hw=6s081-util'
  for(const [path,key] of [[cs,mo],[mit,mc],['csapp/status?hw=csapp-bomblab',mo],['61b/status?hw=cs61b-hw01',mc]])
    assert.equal((await call(path,key)).status,401)
  assert.equal((await call('61c/key','guest:visitor',{action:'issue'})).status,403)
  assert.equal((await call('6s081/status?hw=cs61c-lab01',mo)).status,404)
  const tests=[
    ['61c',mc,architectureAssignments,139,87],
    ['6s081',mo,osAssignments,68,0]
  ] as const
  for(const [route,key,catalog,total,extra] of tests){
    for(const [hw,item] of Object.entries(catalog)){
      const path=route+'/status?hw='+hw
      const initial=await get(call(path,key))
      assert.equal(initial.version,item.courseVersion)
      const results=Object.fromEntries(Object.entries(item.course).map(([q,g])=>[q,g.tests.map(()=>true)]))
      const submit={hw,version:item.courseVersion,track:'course',results}
      const post=(arg:object)=>call(route+'/submit',key,arg)
      assert.equal((await post({...submit,version:'wrong'})).status,400)
      assert.equal((await post({...submit,results:{q1:[1]}})).status,400)
      assert.equal((await post({...submit,results:{q1:[]}})).status,400)
      assert.equal((await get(post(submit))).recorded,Object.keys(results).length)
      const graded=await get(call(path,account))
      assert.equal(graded.history.length,Object.keys(results).length)
      assert.equal(graded.latest.length,Object.keys(results).length)
      assert.equal(graded.progress.total,total)
      assert.equal(graded.progress.supplemental.total,extra)
      const other=await get(call(path,'github:other'))
      assert.deepEqual(other.history,[])
      assert.equal(other.progress.passed,0)
      assert.equal(other.progress.supplemental.passed,0)
    }
  }
  const csProgress=(await get(call(cs,mc))).progress
  assert.deepEqual(csProgress.labs['cs61c-hw01'],{passed:5,total:5})
  assert.deepEqual(csProgress.labs['cs61c-lab03'],{passed:8,total:8})
  assert.equal(csProgress.passed,139)
  assert.equal(csProgress.supplemental.passed,87)
  assert.equal((await get(call(mit,mo))).progress.passed,68)
  const redo={hw:'6s081-util',track:'course',version:osAssignments['6s081-util'].courseVersion,
              results:{q1:[true,false,true]}}
  for(let i=0;i<38;i++) await get(call('6s081/submit',mo,redo))
  const saved=await get(call(mit,account))
  assert.equal(saved.scores.find((x:any)=>x.problem==='q1').best,3)
  assert.equal(saved.history.length,40)
  assert.equal(saved.history[0].passed,2)
  assert.equal(saved.progress.passed,68)
  const older=await get(call(mit+'&before='+saved.history.at(-1).id,account))
  assert.equal(older.history.length,4)
  assert.equal(older.latest.find((x:any)=>x.problem==='q1').passed,2)
  const scopes=async(body:object)=>{
    const token=(await get(call('blog/grant',account,body))).key
    return (await get(call('blog/progress',token))).groups
  }
  const limited=(await get(call('blog/progress',old))).groups
  assert.equal(limited.cs61c,undefined)
  assert.equal(limited.cs61cPractice,undefined)
  assert.equal(limited['6s081'],undefined)
  const onlyC=await scopes({cs61c:true}), onlyMIT=await scopes({'6s081':true})
  assert.deepEqual(onlyC.cs61c,{done:9,total:9})
  assert.deepEqual(onlyC.cs61cPractice,{done:13,total:13})
  assert.equal(onlyC['6s081'],undefined)
  assert.equal(onlyMIT.cs61c,undefined)
  assert.equal(onlyMIT.cs61cPractice,undefined)
  assert.deepEqual(onlyMIT['6s081'],{done:10,total:10})
  const all=await scopes({cs61b:true,csapp:true,cs61c:true,'6s081':true})
  assert.equal(all.csapp.total,8)
  assert.equal(all['6s081'].done,10)
  assert.equal(all.cs61c.done,9)
  await get(call('61c/key',account,{action:'revoke'}))
  assert.equal((await call(cs,mc)).status,401)
  assert.equal((await get(call(mit,mo))).progress.passed,68)
  assert.equal((await get(call(cs,await issue('61c')))).progress.passed,139)
})

function articleEditor() {
  const { env, db } = fixture()
  const blog = 'https://moxiao11.github.io'
  const token = 'mw_' + 'c'.repeat(64)
  const endpoint = origin + '/api/blog/'
  db.exec("INSERT INTO sessions VALUES ('blog-owner','github:189448188','author',unixepoch()+60)")
  db.prepare("INSERT INTO blog_editors VALUES (?, 'blog-owner', unixepoch()+60)").run(sha(token))
  const call = (path: string, body?: object, auth = true, site = blog) =>
    app.request(
      endpoint + path,
      {
        method: body ? 'PATCH' : 'GET',
        headers: {
          Origin: site,
          ...(auth ? { Authorization: 'Bearer ' + token } : {}),
          ...(body ? { 'Content-Type': 'application/json' } : {}),
        },
        body: body ? JSON.stringify(body) : undefined,
      },
      env,
    )
  const id = crypto.randomUUID()
  const article = {
    title: '晚自习',
    summary: '路灯',
    date: '2026-12-29',
    section: 'campus',
    tags: ['随笔'],
    body: '## 一段记录\n\n晚安',
  }
  const update = (action: string, revision: number, fields = {}) =>
    call('studio/' + id, { action, revision, requestId: crypto.randomUUID(), ...fields })
  const publicRead = (path: string) => call(path, undefined, false)
  return { db, article, id, call, publicRead, update }
}

test('博客长文只有作者能管理，未发布文本不会进入公开列表、搜索或原文', async (t) => {
  const { db, article, id, call, publicRead, update } = articleEditor()
  t.after(() => db.close())
  assert.equal((await publicRead('studio/list')).status, 401)
  assert.equal((await publicRead('studio/' + id)).status, 401)
  assert.equal((await call('studio/' + id, { action: 'save', article }, false)).status, 401)
  assert.equal((await call('studio/list', undefined, true, 'https://visitor.invalid')).status, 403)
  assert.equal((await call('studio/' + id, { action: 'save' }, true, 'http://127.0.0.1:4321')).status, 403)
  assert.equal((await update('save', 0, { article })).status, 200)
  assert.equal((await publicRead('posts/' + id)).status, 404)
  for (const endpoint of ['posts', 'posts?full=1'])
    assert.deepEqual(await (await publicRead(endpoint)).json(), { posts: [], after: null })
  const mine = (await (await call('studio/list')).json()) as any
  assert.equal(mine.posts[0].title, article.title)
  assert.equal(mine.posts[0].body, undefined)
  assert.equal((await update('publish', 1, { article })).status, 200)
  const second = { ...article, title: '未公开的修订', body: '私密内容' }
  assert.equal((await update('save', 2, { article: second })).status, 200)
  for (const endpoint of ['posts', 'posts?full=1', 'posts/' + id]) {
    const r = await publicRead(endpoint)
    assert.equal(r.status, 200)
    const text = await r.text()
    assert(!text.includes('未公开的修订') && !text.includes('私密内容') && !text.includes('write_id'))
    assert(text.includes('晚自习'))
    assert.equal(text.includes('晚安'), endpoint !== 'posts')
  }
  assert.equal(((await (await call('studio/' + id)).json()) as any).body, second.body)
  assert.equal((await update('revert', 3)).status, 200)
  assert.equal(((await (await call('studio/' + id)).json()) as any).body, article.body)
  assert.equal((await update('delete', 4)).status, 400)
  assert.equal((await update('withdraw', 4)).status, 200)
  assert.equal((await publicRead('posts/' + id)).status, 404)
  assert.equal((await update('delete', 5)).status, 200)
  assert.equal((await call('studio/' + id)).status, 404)
})

test('长文公开图片与草稿分开，撤回后不再可读，清理只影响本篇不再引用的配图', async (t) => {
  const { db, article, id, call, publicRead, update } = articleEditor()
  t.after(() => db.close())
  const image = crypto.randomUUID(),
    cover = crypto.randomUUID()
  const webp = Buffer.alloc(28)
  webp.write('RIFF')
  webp.writeUInt32LE(webp.length - 8, 4)
  webp.write('WEBPVP8 ', 8)
  const bytes = webp.toString('base64')
  const illustrated = { ...article, body: '图文\n\n![校园](attach/' + image + '.webp)' }
  const publicAsset = 'posts/' + id + '/image/'
  assert.equal((await update('save', 0, { article: illustrated, files: { [image]: 'bad' } })).status, 400)
  assert.equal((await update('save', 0, { article: illustrated })).status, 400)
  assert.equal((await update('save', 0, { article: illustrated, files: { [image]: bytes } })).status, 200)
  assert.equal((await publicRead('studio/' + id + '/image/' + image)).status, 401)
  assert.equal((await call('studio/' + id + '/image/' + image)).status, 200)
  assert.equal((await publicRead(publicAsset + image)).status, 404)
  assert.equal((await update('publish', 1, { article: illustrated })).status, 200)
  const publicImg = await publicRead(publicAsset + image)
  assert.equal(publicImg.headers.get('content-type'), 'image/webp')
  assert.deepEqual(Buffer.from(await publicImg.arrayBuffer()), webp)
  const next = { ...article, cover }
  assert.equal((await update('save', 2, { article: next, files: { [cover]: bytes } })).status, 200)
  assert.equal((await publicRead(publicAsset + image)).status, 200)
  assert.equal((await publicRead(publicAsset + cover)).status, 404)
  assert.equal((await update('publish', 3, { article: next })).status, 200)
  assert.equal((await publicRead(publicAsset + cover)).status, 200)
  assert.equal((await publicRead(publicAsset + image)).status, 404)
  assert.equal((await call('studio/' + id + '/image/' + image)).status, 404)
  assert.equal((await update('withdraw', 4)).status, 200)
  assert.equal((await publicRead(publicAsset + cover)).status, 404)
  assert.equal((await call('studio/' + id + '/image/' + cover)).status, 200)
  assert.equal((await update('delete', 5)).status, 200)
  assert.equal((await call('studio/' + id + '/image/' + cover)).status, 404)
})

test('长文处理重试、失效授权、版本冲突和字段限制', async (t) => {
  const { db, article, id, call, update } = articleEditor()
  t.after(() => db.close())
  for (const invalid of [
    { title: '' },
    { title: '!'.repeat(101) },
    { date: '2026-02-31' },
    { body: '  ' },
    { tags: ['a', 'b', 'c', 'd', 'e', 'f'] },
    { section: 'unknown' },
    { section: 'courses', course: '../test' },
    { body: 'a'.repeat(100001) },
  ])
    assert.equal((await update('publish', 0, { article: { ...article, ...invalid } })).status, 400)
  const document = { ...article, section: 'courses', course: 'cs61a', body: '汉'.repeat(12000) }
  const first = { action: 'save', requestId: crypto.randomUUID(), article: document, revision: 0 }
  const r = await call('studio/' + id, first)
  assert.equal(r.status, 200)
  assert.deepEqual(await r.json(), await (await call('studio/' + id, first)).json())
  assert.equal((await update('publish', 0, { article })).status, 409)
  assert.equal((await update('save', 1, { article })).status, 200)
  assert.equal((await update('save', 1, { article: document })).status, 409)
  db.exec('UPDATE sessions SET expires=unixepoch()-10')
  assert.equal((await call('studio/list')).status, 401)
  assert.equal((await update('publish', 2, { article })).status, 401)
})

test('长文生成摘要且不向读者返回编辑设置，目录和全文搜索都能完整翻页', async (t) => {
  const { db, id, article, call, publicRead, update } = articleEditor()
  t.after(() => db.close())
  const source = { ...article, summary: '', body: '## 读书\n\n**咖啡** 和 [图书馆](https://example.org)。' }
  const saved = await update('publish', 0, { article: source, mode: 'rich' })
  assert.equal(saved.status, 200)
  const doc = (await (await publicRead('posts/' + id)).json()) as any
  assert.equal(doc.summary, '咖啡 和 图书馆。')
  assert.equal(doc.mode, undefined)
  const draft = (await (await call('studio/' + id)).json()) as any
  assert.equal(draft.summary, '')
  assert.equal(draft.mode, 'rich')
  const ids = [id]
  for (let i = 0; i < 83; i++) {
    const key = crypto.randomUUID()
    const res = await call('studio/' + key, {
      action: i === 10 ? 'save' : 'publish',
      article: { ...article, title: '笔记 ' + i },
      requestId: crypto.randomUUID(),
      revision: 0,
    })
    assert.equal(res.status, 200)
    if (i !== 10) ids.push(key)
  }
  for (const path of ['posts', 'posts?full=1', 'studio/list']) {
    const seen = new Set<string>()
    let after = ''
    let reps = 0
    do {
      const res = await call(
        path + (after ? (path.includes('?') ? '&' : '?') + 'after=' + after : ''),
        undefined,
        path.startsWith('studio'),
      )
      assert.equal(res.status, 200)
      const body = (await res.json()) as any
      for (const item of body.posts) {
        assert(!seen.has(item.id))
        assert.equal(typeof item.body, path.includes('full=1') ? 'string' : 'undefined')
        if (path.startsWith('posts')) assert.equal(item.mode, undefined)
        seen.add(item.id)
      }
      assert(++reps < 10)
      after = body.after
    } while (after)
    assert(reps > 1)
    if (path.startsWith('posts')) assert.deepEqual(seen, new Set(ids))
    else assert.equal(seen.size, 84)
    assert.equal((await call(path + (path.includes('?') ? '&' : '?') + 'after=bad')).status, 400)
  }
})

test('两个窗口同时写入时只保留首个成功保存的版本，公开内容保持不变', async (t) => {
  const { db, id, article, call, publicRead, update } = articleEditor()
  t.after(() => db.close())
  assert.equal((await update('publish', 0, { article })).status, 200)
  const edits = await Promise.all(
    ['甲', '乙'].map((title) => update('save', 1, { article: { ...article, title } })),
  )
  assert.deepEqual(edits.map((r) => r.status).sort(), [200, 409])
  const next = (await (await call('studio/' + id)).json()) as any
  assert.equal(next.title, edits[0].status === 200 ? '甲' : '乙')
  assert.equal(next.revision, 2)
  assert.equal(((await (await publicRead('posts/' + id)).json()) as any).title, article.title)
  assert.equal((await update('withdraw', 1)).status, 409)
  assert.equal((await update('revert', 2)).status, 200)
  assert.equal((await update('publish', 3, { article: { ...article, title: '修订' } })).status, 200)
  const later = (await (await publicRead('posts/' + id)).json()) as any
  assert.equal(later.title, '修订')
  assert.equal(later.revision, 4)
  assert.equal(later.published, next.published)
})
