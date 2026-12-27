import { author, blogOrigin as blog } from './blog'
import { Hono, type Context } from 'hono'
import { getCookie } from 'hono/cookie'
import { html } from 'hono/html'
import type { Env } from './index'
import { assignments, javaAssignments, systemAssignments, architectureAssignments, osAssignments } from './cs61a'
import { courses, totals } from './course'
import { problems, version } from './grade'

type Unit = {
  id: string
  group: 'homework' | 'lab' | 'project' | 'cmu' | 'cs61b' | 'csapp' | '6s081' | 'cs61c' | 'cs61cPractice'
  version: string
  required: Record<string, number>
}
const allUnits: Unit[] = [{ id: 'hw0', group: 'cmu', version, required: problems }]
for (const [id, course] of Object.entries(courses))
  allUnits.push({ id, group: 'cmu', version: course.version, required: totals(course) })
for (const [id, item] of Object.entries({ ...assignments, ...javaAssignments, ...systemAssignments, ...architectureAssignments, ...osAssignments })) {
  if (item.mode === 'manual' || item.mode === 'archive') continue
  if (id.endsWith('-contest') || id === 'cs61b-proj2-extra') continue
  const practice = id.startsWith('cs61c-') && Object.values(item.course).every(g => g.optional)
  const group = practice ? 'cs61cPractice' : id.startsWith('cs61c-') ? 'cs61c' :
    id.startsWith('6s081-') ? '6s081' : id.startsWith('csapp-') ? 'csapp' : id.startsWith('cs61b-')
    ? 'cs61b'
    : id.startsWith('cs61a-hw')
      ? 'homework'
      : id.startsWith('cs61a-lab')
        ? 'lab'
        : 'project'
  const required = Object.fromEntries(
    Object.entries(item.course)
      .filter(([, q]) => practice || !q.optional)
      .map(([name, q]) => [name, q.tests.length]),
  )
  if (Object.keys(required).length) allUnits.push({ id, group, version: item.courseVersion, required })
}

type Score = { version: string; problem: string; best: number; latest: number; created: number }
async function summarize(db: D1Database, owner: string, includeJava: boolean, includeSystems: boolean, includeC: boolean, includeMIT: boolean) {
  const units = allUnits.filter((u) =>
    (u.group !== 'cs61b' || includeJava) && (u.group !== 'csapp' || includeSystems) &&
    (!['cs61c','cs61cPractice'].includes(u.group) || includeC) && (u.group !== '6s081' || includeMIT))
  // Keep each D1 statement below the bound-parameter limit as courses grow.
  const scores: Score[] = []
  for (let offset = 0; offset < units.length; offset += 80) {
    const batch = units.slice(offset,offset+80)
    const { results } = await db.prepare(
      `SELECT version, problem, MAX(passed) AS best, MAX(id) AS latest, MAX(created) AS created
       FROM attempts WHERE owner=? AND version IN (${batch.map(() => '?').join(',')}) GROUP BY version, problem`,
    ).bind(owner, ...batch.map(u => u.version)).all<Score>()
    scores.push(...results)
  }
  const groups = new Map<string, { done: number; total: number }>()
  const finished = new Set<string>()
  const canonical = (id: string) => (id === 'cs61a-animator-ts' ? 'cs61a-animator' : id)
  const started: { id: string; latest: number; created: number }[] = []
  const counted = new Set<string>()
  for (const unit of units) {
    const key = canonical(unit.id)
    const stats = groups.get(unit.group) || { done: 0, total: 0 }
    groups.set(unit.group, stats)
    if (!counted.has(key)) stats.total++
    counted.add(key)
    const rows = scores.filter(
      (r) => r.version === unit.version && Object.hasOwn(unit.required, r.problem),
    )
    if (!rows.length) continue
    const last = rows.reduce((a, b) => (a.latest > b.latest ? a : b))
    started.push({ id: unit.id, latest: last.latest, created: last.created })
    // Each variant must pass on its own. Never combine checks across languages.
    if (
      !finished.has(key) &&
      Object.entries(unit.required).every(([name, n]) => rows.some((r) => r.problem === name && r.best === n))
    ) {
      finished.add(key)
      stats.done++
    }
  }
  started.sort((a, b) => b.latest - a.latest)
  const last = started[0]
  const lastGroup = units.find((u) => u.id === last?.id)?.group
  const next =
    started.find((s) => !finished.has(canonical(s.id))) ??
    units.find((u) => u.group === lastGroup && !finished.has(canonical(u.id))) ??
    units.find((u) => u.group === 'lab' && !finished.has(canonical(u.id))) ??
    units.find((u) => !finished.has(canonical(u.id)))
  return {
    groups: Object.fromEntries(groups),
    last: last ? { id: last.id, created: last.created } : null,
    next: next?.id ?? null,
  }
}

type C = Context<Env>
type User = { owner: string; label: string }
export function progress(
  session: (c: C) => Promise<User | null>,
  digest: (s: string) => Promise<string>,
  random: () => string,
) {
  const api = new Hono<Env>()
  api.get('/connect', async (c) => {
    const account = await session(c)
    const signedIn = account?.owner.startsWith('github:')
    const editing = c.req.query('mode') === 'editor'
    const allowed = editing ? account?.owner === author : signedIn
    const title = editing ? '登录手记编辑器' : '在手记里查看学习进度'
    const nonce = random()
    c.header(
      'Content-Security-Policy',
      `default-src 'none'; style-src 'nonce-${nonce}'; script-src 'nonce-${nonce}'; frame-ancestors 'none'; base-uri 'none'; connect-src 'self'; form-action 'none'`,
    )
    c.header('X-Frame-Options', 'DENY')
    return c.html(
      html`<!doctype html>
        <html lang="zh-CN">
          <head>
            <meta charset="utf-8" />
            <meta name="viewport" content="width=device-width,initial-scale=1" />
            <title>${title} · MoGrade</title>
            <style nonce="${nonce}">
              body {
                margin: 0;
                background: #f4f8ff;
                color: #172239;
                font:
                  16px/1.8 system-ui,
                  sans-serif;
              }
              main {
                max-width: 24rem;
                margin: 9vh auto;
                padding: 2rem;
              }
              b {
                color: #2764ed;
              }
              h1 {
                font-size: 1.55rem;
              }
              p {
                color: #46546a;
              }
              small {
                display: block;
                margin: 1rem 0;
              }
              a,
              button {
                display: inline-block;
                padding: 0.6rem 1.15rem;
                border: 0;
                border-radius: 0.8rem;
                color: white;
                background: #2764ed;
                text-decoration: none;
                cursor: pointer;
                font: inherit;
              }
              #cancel {
                color: #526181;
                background: none;
              }
              [hidden] {
                display: none;
              }
            </style>
          </head>
          <body>
            <main>
              <b>MoGrade × Moxiao</b>
              <h1>${title}</h1>
              ${signedIn ? html`<p>当前账号 <strong>@${account!.label}</strong></p>` : ''}
              ${
                editing
                  ? html`<p>
                        ${
                          signedIn && !allowed
                            ? '这个账号没有发布权限。请用博客作者的账号重新登录。'
                            : '登录后可以发碎碎念、改近况、管理公开歌单。发布后所有访客都能看到或收听。'
                        }
                      </p>
                      <small>仅限 @moxiao11，授权仅对手记编辑有效，最长 12 小时。可随时退出编辑。</small>`
                  : html`<p>
                        连接后，${blog(c)} 可以显示你的 CS 61A、CS 61B、CS 61C、CS:APP、MIT 6.S081 和 CMU
                        作业完成数、最近提交时间和下次要做的作业。
                      </p>
                      <small
                        >授权只读，最长 12 小时。博客不会收到源码、单题成绩或提交密钥。退出登录后连接失效。</small
                      >`
              }
              <p role="status">${c.req.query('error') ? 'GitHub 登录未完成，请重试。' : ''}</p>
              ${
                allowed
                  ? html`<button id="connect">${editing ? '进入编辑模式' : '允许查看进度'}</button>`
                  : html`<a href="/api/github?back=${editing ? 'editor' : 'blog'}"
                      >${signedIn ? '换一个 GitHub 账号' : '用 GitHub 登录'}</a
                    >`
              }
              <button id="cancel">取消</button>
              <script nonce="${nonce}">
                const statusLine = document.querySelector('[role=status]')
                const button = document.querySelector('#connect')
                const cancel = document.querySelector('#cancel')
                cancel.onclick = () => window.close()
                if (button) {
                  const origin = '${blog(c)}'
                  button.disabled = true
                  const timer = setTimeout(() => {
                    statusLine.textContent =
                      '已登录。请关闭本页，回到博客再次点击「${editing ? '作者登录' : '连接 MoGrade'}」。'
                    cancel.textContent = '关闭'
                  }, 2500)
                  window.addEventListener('message', (event) => {
                    if (event.origin !== origin || event.source !== opener || event.data !== 'blog:ready')
                      return
                    clearTimeout(timer)
                    statusLine.textContent = ''
                    button.disabled = false
                  })
                  if (opener) opener.postMessage('mograde:ready', origin)
                  button.onclick = async () => {
                    button.disabled = true
                    try {
                      const reply = await fetch('/api/blog/${editing ? 'editor' : 'grant'}', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(${editing ? 'true' : 'false'} ? {} : {cs61b:true,csapp:true,cs61c:true,"6s081":true}),
                      })
                      if (!reply.ok) throw Error()
                      const { key } = await reply.json()
                      opener.postMessage(
                        { type: '${editing ? 'blog:author' : 'mograde:connected'}', key },
                        origin,
                      )
                      window.close()
                    } catch {
                      statusLine.textContent = '连接失败，请刷新本页后再试。'
                      button.disabled = false
                    }
                  }
                }
              </script>
            </main>
          </body>
        </html>`,
    )
  })

  api.post('/grant', async (c) => {
    const account = await session(c)
    if (!account?.owner.startsWith('github:')) return c.json({ error: '请登录 GitHub' }, 403)
    const consent = await c.req.json<{ cs61b?: boolean; csapp?: boolean; cs61c?: boolean; "6s081"?: boolean }>().catch(() => null)
    const key = 'mp_' + random()
    const hash = await digest(key)
    const sid = await digest(getCookie(c, 'mg_session')!)
    await c.env.DB.batch([
      c.env.DB.prepare('DELETE FROM blog_progress WHERE expires<=unixepoch()'),
      c.env.DB.prepare('INSERT INTO blog_progress VALUES(?,?,unixepoch()+43200)').bind(hash, sid),
      ...(['cs61c', '6s081'] as const).filter(course => consent?.[course] === true)
        .map(course => c.env.DB.prepare('INSERT INTO blog_riscv VALUES(?,?)').bind(hash, course)),
      ...(consent?.csapp === true ? [c.env.DB.prepare('INSERT INTO blog_csapp VALUES(?)').bind(hash)] : []),
      ...(consent?.cs61b === true ? [c.env.DB.prepare('INSERT INTO blog_cs61b VALUES(?)').bind(hash)] : []),
    ])
    return c.json({ key })
  })

  api.use('/progress', async (c, next) => {
    c.header('Vary', 'Origin')
    if (c.req.header('Origin') !== blog(c)) return c.json({ error: '来源不符' }, 403)
    c.header('Access-Control-Allow-Origin', blog(c))
    if (c.req.method === 'OPTIONS') {
      c.header('Access-Control-Allow-Headers', 'Authorization')
      c.header('Access-Control-Allow-Methods', 'GET, DELETE')
      return c.body(null, 204)
    }
    await next()
  })
  api.on(['GET', 'DELETE'], '/progress', async (c) => {
    const key = c.req.header('Authorization')?.match(/^Bearer (mp_[0-9a-f]{64})$/)?.[1]
    if (!key) return c.json({ error: '请先连接 MoGrade' }, 401)
    const hash = await digest(key)
    if (c.req.method === 'DELETE') {
      await c.env.DB.prepare('DELETE FROM blog_progress WHERE digest=?').bind(hash).run()
      return c.body(null, 204)
    }
    const grant = await c.env.DB.prepare(
      `SELECT s.owner, b.digest IS NOT NULL AS cs61b, a.digest IS NOT NULL AS csapp,
      EXISTS(SELECT 1 FROM blog_riscv r WHERE r.digest=g.digest AND r.course='cs61c') AS architecture,
      EXISTS(SELECT 1 FROM blog_riscv r WHERE r.digest=g.digest AND r.course='6s081') AS mit FROM blog_progress g JOIN sessions s ON g.session_digest=s.digest
      LEFT JOIN blog_cs61b b ON b.digest=g.digest
      LEFT JOIN blog_csapp a ON a.digest=g.digest
      WHERE g.digest=? AND g.expires>unixepoch() AND s.expires>unixepoch()`,
    )
      .bind(hash)
      .first<{ owner: string; cs61b: number; csapp: number; architecture: number; mit: number }>()
    if (!grant?.owner.startsWith('github:')) return c.json({ error: '连接已过期' }, 401)
    return c.json(await summarize(c.env.DB, grant.owner, !!grant.cs61b, !!grant.csapp, !!grant.architecture, !!grant.mit))
  })
  return api
}
