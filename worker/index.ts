export { MusicLibrary } from './music'
import { radio } from './charts'
import { publishing } from './blog'
import { progress } from './progress'
import { assignment, berkeley } from './cs61a'
import { Hono, type Context } from 'hono'
import { getCookie, setCookie, deleteCookie } from 'hono/cookie'
import { bodyLimit } from 'hono/body-limit'
import { extraInfo, extraResult } from './extra'
import { courseFor, publicResult, totals } from './course'
import { grade, isProblem, problems, readReference, version } from './grade'

import { sources, isUpload } from './sources'

export type Env = { Bindings: {
  MUSIC: DurableObjectNamespace
  SOURCES?: R2Bucket
  DB: D1Database
  HW0_REFERENCE?: string
  GITHUB_CLIENT_ID?: string
  GITHUB_CLIENT_SECRET?: string
  LIMIT: RateLimit
} }
type C = Context<Env>
type User = { owner: string, label: string }
const app = new Hono<Env>()
const random = () => crypto.randomUUID().replaceAll('-', '') + crypto.randomUUID().replaceAll('-', '')
const sha = async (s: string) => {
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s))
  return btoa(String.fromCharCode(...new Uint8Array(bytes))).replaceAll('+','-').replaceAll('/','_').replace(/=+$/, '')
}
const oauth = (c: C) => Boolean(c.env.GITHUB_CLIENT_ID && c.env.GITHUB_CLIENT_SECRET)
const cookie = (c: C, maxAge: number) => ({
  path: '/', httpOnly: true, secure: c.req.url.startsWith('https:'), sameSite: 'Lax' as const, maxAge
})

async function session(c: C, sid = getCookie(c, 'mg_session')) {
  if (!sid) return null
  return c.env.DB.prepare('SELECT owner,label FROM sessions WHERE digest=? AND expires>unixepoch()')
    .bind(await sha(sid)).first<User>()
}
async function login(c: C, owner: string, label: string) {
  const key = random()
  const duration = 30 * 86400
  await c.env.DB.batch([
    c.env.DB.prepare('DELETE FROM sessions WHERE expires<=unixepoch()'),
    c.env.DB.prepare('INSERT INTO sessions VALUES(?,?,?,unixepoch()+?)')
      .bind(await sha(key), owner, label, duration)
  ])
  setCookie(c, 'mg_session', key, cookie(c, duration))
}

app.use('/api/*', async (c, next) => {
  c.header('Cache-Control', 'no-store')
  c.header('Referrer-Policy', 'no-referrer')
  const origin = c.req.header('Origin')
  if (c.req.method === 'PUT' && (!isUpload(c) || (origin && origin !== new URL(c.req.url).origin)))
    return c.json({error:'无效的同步请求'},403)
  if (c.req.method === 'POST' && (origin && origin !== new URL(c.req.url).origin ||
      !/^application\/json(?:;|$)/i.test(c.req.header('Content-Type') || ''))) {
    return c.json({error:'只接受本站 JSON 请求'}, 403)
  }
  const key = c.req.header('CF-Connecting-IP') || 'local'
  if (!(await c.env.LIMIT.limit({key})).success) return c.json({error:'操作过于频繁，请稍后重试'}, 429)
  await next()
})
const smallBody = bodyLimit({ maxSize: 8192, onError: c => c.json({error:'结果超出 8 KiB'}, 413) })
const noteBody = bodyLimit({maxSize:512000,onError:c=>c.json({error:'配图过大，请换一张。'},413)})
const articleBody = bodyLimit({maxSize: 5 * 1024 * 1024, onError: c => c.json({error:"文章和图片合计过大。"},413)})
app.use('/api/*', (c,next) => {
  if(isUpload(c)) return next()
  // Music uploads have an editor check and a dedicated size limit before forwarding.
  if(c.req.method==='PATCH' && c.req.path==='/api/blog/music') return next()
  if(c.req.method==='PATCH' && c.req.path==='/api/blog/desk') return noteBody(c,next)
  if(c.req.method==='PATCH' && c.req.path.startsWith('/api/blog/studio/')) return articleBody(c,next)
  return smallBody(c,next)
})
app.route('/api/radio', radio)
app.route('/api/source', sources(async c=>(await session(c))?.owner,sha,random))
app.route('/api/61a', berkeley(session,sha,random))
app.route('/api/61b', berkeley(session,sha,random,'61b'))
app.route('/api/61c', berkeley(session,sha,random,'61c'))
app.route('/api/6s081', berkeley(session,sha,random,'6s081'))
app.route('/api/csapp', berkeley(session,sha,random,'csapp'))
app.route('/api/blog', progress(session,sha,random))
app.route('/api/blog', publishing(session,sha,random))
app.onError((_, c) => c.json({error:'服务暂时不可用，请稍后重试'}, 500))

app.post('/api/guest', async c => {
  if (!await session(c)) await login(c, 'guest:' + random(), '本机访客')
  return c.json({ok:true})
})
function returnTab(hw?: string, back?: string) {
  if (back === 'editor') return 'editor'
  if (back === 'blog') return 'blog'
  if (back === 'key') return 'key'
  if (back === 'history' && assignment(hw)) return 'history'
  return 'home'
}
function returnTo(hw?: string, back?: string, error = false, track?: string) {
  if (back === 'editor') return '/api/blog/connect?mode=editor' + (error ? '&error=oauth' : '')
  if (back === 'blog') return '/api/blog/connect' + (error ? '?error=oauth' : '')
  const params = new URLSearchParams()
  if (courseFor(hw) || assignment(hw)) params.set('hw', hw!)
  if (track === 'extra') params.set('track', 'extra')
  if (error) params.set('error', 'oauth')
  const tab = returnTab(hw, back)
  return '/' + (params.size ? '?' + params : '') + (tab === 'home' ? '' : '#' + tab)
}

app.get('/api/github', async c => {
  const hw = c.req.query('hw')
  const back = c.req.query('back')
  const track = c.req.query('track') === 'extra' ? 'extra' : 'course'
  if (!oauth(c)) return c.redirect(returnTo(hw, back, true, track))
  const state = random()
  const verifier = random()
  const context = [state, verifier, courseFor(hw) || assignment(hw) ? hw : 'hw0', returnTab(hw, back), track]
  setCookie(c, 'mg_state', context.join('.'), cookie(c, 600))
  const query = new URLSearchParams({
    client_id: c.env.GITHUB_CLIENT_ID!, state,
    redirect_uri: new URL('/api/callback', c.req.url).href,
    code_challenge: await sha(verifier), code_challenge_method: 'S256'
  })
  return c.redirect('https://github.com/login/oauth/authorize?' + query)
})

// Use GitHub's token once to obtain the immutable account ID. Never persist
// the access token, refresh token, or the rest of the profile.
async function githubUser(c: C, code: string, verifier: string): Promise<User | null> {
  // Reject 3xx via the response.ok checks. This Workers compatibility date
  // only supports manual/follow, and credentials must never follow redirects.
  const exchange = await fetch('https://github.com/login/oauth/access_token', {
    method:'POST', headers:{Accept:'application/json', 'User-Agent':'MoGrade'}, redirect:'manual', signal:AbortSignal.timeout(10000),
    body:new URLSearchParams({
      client_id:c.env.GITHUB_CLIENT_ID!, client_secret:c.env.GITHUB_CLIENT_SECRET!,
      code, code_verifier:verifier, redirect_uri:new URL('/api/callback', c.req.url).href
    })
  })
  if (!exchange.ok) return null
  const token = await exchange.json<{access_token?:string}>()
  if (!token.access_token) return null
  const response = await fetch('https://api.github.com/user', {
    headers:{Authorization:'Bearer ' + token.access_token, 'User-Agent':'MoGrade', Accept:'application/vnd.github+json'},
    redirect:'manual', signal:AbortSignal.timeout(10000)
  })
  if (!response.ok) return null
  const profile = await response.json<{id?:number, login?:string}>()
  if (!profile.id || !Number.isSafeInteger(profile.id) || profile.id < 1 ||
      typeof profile.login !== 'string' || !profile.login.trim()) return null
  return {owner:'github:' + profile.id, label:profile.login}
}

app.get('/api/callback', async c => {
  const [state, verifier, hw, back, track] = (getCookie(c, 'mg_state') || '').split('.')
  deleteCookie(c, 'mg_state', {path:'/'})
  const code = c.req.query('code')
  if (!oauth(c) || !code || !state || !verifier || c.req.query('state') !== state) {
    return c.redirect(returnTo(hw, back, true, track))
  }
  const profile = await githubUser(c, code, verifier).catch(() => null)
  if (!profile) return c.redirect(returnTo(hw, back, true, track))

  // Park an existing visitor session without copying its attempts or keys to
  // another owner. Its original expiry in D1 still applies.
  const sid = getCookie(c, 'mg_session')
  if (sid && (await session(c, sid))?.owner.startsWith('guest:')) {
    setCookie(c, 'mg_guest', sid, cookie(c, 30 * 86400))
  }
  await login(c, profile.owner, profile.label)
  return c.redirect(returnTo(hw, back, false, track))
})
app.post('/api/logout', async c => {
  const sid = getCookie(c, 'mg_session')
  const guest = getCookie(c, 'mg_guest')
  if (sid) await c.env.DB.prepare('DELETE FROM sessions WHERE digest=?').bind(await sha(sid)).run()
  deleteCookie(c, 'mg_guest', {path:'/'})
  deleteCookie(c, 'mg_state', {path:'/'})
  if (guest && (await session(c, guest))?.owner.startsWith('guest:')) {
    setCookie(c, 'mg_session', guest, cookie(c, 30 * 86400))
  } else {
    deleteCookie(c, 'mg_session', {path:'/'})
  }
  return c.json({ok:true})
})

app.post('/api/token', async c => {
  const user = await session(c)
  if (!user) return c.json({error:'请先登录或使用访客模式'}, 401)
  const token = 'mg_' + random()
  const readSource=user.owner.startsWith('github:') && (await c.req.json<Record<string,unknown>>().catch(()=>null))?.readSource===true
  const hash=await sha(token)
  await c.env.DB.batch([
    c.env.DB.prepare('INSERT OR REPLACE INTO tokens VALUES(?,?,unixepoch()+86400)').bind(user.owner,hash),
    readSource ? c.env.DB.prepare('INSERT OR REPLACE INTO source_readers VALUES(?,?)').bind(user.owner,hash)
      : c.env.DB.prepare('DELETE FROM source_readers WHERE owner=?').bind(user.owner)
  ])
  return c.json({token})
})
app.post('/api/revoke', async c => {
  const user = await session(c)
  if (!user) return c.json({error:'请先登录'}, 401)
  await c.env.DB.prepare('DELETE FROM tokens WHERE owner=?').bind(user.owner).run()
  return c.json({ok:true})
})
function bestScores(c: C, owner: string, version: string) {
  return c.env.DB.prepare(`SELECT problem,max(passed) AS best,count(*) AS attempts FROM attempts
    WHERE owner=? AND version=? GROUP BY problem`).bind(owner, version)
}

app.get('/api/dashboard', async c => {
  const user = await session(c)
  const hw = c.req.query('hw') ?? 'hw0'
  const course = courseFor(hw)
  if (hw !== 'hw0' && !course) return c.json({error:'作业不存在'}, 404)
  const track = c.req.query('track') ?? 'course'
  const extra = track === 'extra' ? extraInfo(hw) : undefined
  if (track !== 'course' && !extra) return c.json({error:'测评类型不存在'}, 400)
  const revision = extra?.version ?? course?.version ?? version
  const base = { github:oauth(c), ready:!!extra || !!course || !!readReference(c.env.HW0_REFERENCE),
    extra:extra?.groups,
    version:revision, label:user?.label || null, guest:user?.owner.startsWith('guest:') || false }
  if (!user) return c.json({...base, active:false, scores:[], history:[]})
  const query = (sql:string) => c.env.DB.prepare(sql).bind(user.owner, revision)
  const [scores, history, tokens] = await c.env.DB.batch([
    bestScores(c, user.owner, revision),
    query(`SELECT id,problem,passed,total,checks,created FROM attempts
      WHERE owner=? AND version=? ORDER BY id DESC LIMIT 30`),
    c.env.DB.prepare('SELECT 1 FROM tokens WHERE owner=? AND expires>unixepoch()').bind(user.owner)
  ])
  return c.json({...base, active:!!tokens.results.length, scores:scores.results, history:history.results})
})
async function tokenOwner(c: C) {
  const token = c.req.header('Authorization')?.match(/^Bearer (mg_[a-f0-9]{64})$/)?.[1]
  return token && await c.env.DB.prepare('SELECT owner FROM tokens WHERE digest=? AND expires>unixepoch()')
    .bind(await sha(token)).first<string>('owner')
}

const invalidKey = (c: C) => c.json({error:'密钥无效或已过期。请重新获取 MoGrade 密钥并运行连接单元。'}, 401)

// Colab can read only the owner’s best scores. A key cannot access sessions or manage other keys.
app.get('/api/status', async c => {
  const owner = await tokenOwner(c)
  if (!owner) return invalidKey(c)
  const hw = c.req.query('hw') ?? 'hw0'
  const track = c.req.query('track') ?? 'course'
  if (track === 'extra') {
    const extra = extraInfo(hw)
    if (!extra) return c.json({error:'作业不存在'}, 404)
    const scores = await bestScores(c, owner, extra.version).all()
    return c.json({...extra, scores:scores.results})
  }
  if (track !== 'course') return c.json({error:'测评类型不存在'}, 400)
  const course = courseFor(hw)
  if (course) {
    const scores = await bestScores(c, owner, course.version).all()
    return c.json({...course, problems:totals(course), scores:scores.results})
  }
  if (hw !== 'hw0') return c.json({error:'作业不存在'}, 404)
  if (!readReference(c.env.HW0_REFERENCE)) return c.json({error:'本站尚未加载评分基准'}, 503)
  const scores = await bestScores(c, owner, version).all()
  return c.json({version, problems, scores:scores.results})
})

app.post('/api/submit', async c => {
  const owner = await tokenOwner(c)
  if (!owner) return invalidKey(c)
  const body = await c.req.json<Record<string, unknown>>().catch(() => null)
  if (!body || typeof body.problem !== 'string' || typeof body.version !== 'string') {
    return c.json({error:'题目或客户端版本不匹配'}, 400)
  }
  const {problem: name, version: revision, values} = body
  let result
  if (body.track === 'extra') {
    result = extraResult(body.hw, revision, name, values)
    if (!result) return c.json({error:'加测题目或版本不匹配，请重新运行准备单元。'}, 400)
  } else if (body.track !== undefined && body.track !== 'course') {
    return c.json({error:'测评类型不存在'}, 400)
  } else if (body.hw === undefined || body.hw === 'hw0') {
    if (revision !== version || !isProblem(name)) return c.json({error:'题目或客户端版本不匹配'}, 400)
    if (!Array.isArray(values) || values.length !== problems[name]) {
      return c.json({error:'检查点数量不正确'}, 400)
    }
    const reference = readReference(c.env.HW0_REFERENCE)
    if (!reference) return c.json({error:'站点尚未配置 HW0 评分基准'}, 503)
    result = grade(name, values, reference[name])
  } else {
    result = publicResult(body.hw, revision, name, values)
    if (!result) return c.json({error:'作业、题目或测试用例数量不匹配，请检查课程版本。'}, 400)
  }
  await c.env.DB.prepare(`INSERT INTO attempts(owner, version, problem, checks, passed, total)
    VALUES(?, ?, ?, ?, ?, ?)`)
    .bind(owner, revision, name, JSON.stringify(result.checks), result.passed, result.total).run()
  return c.json(result)
})
app.notFound(c => c.json({error:'路径不存在'},404))
export default app
