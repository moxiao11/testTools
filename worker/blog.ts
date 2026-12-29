import { Hono, type Context } from 'hono'
import { getCookie } from 'hono/cookie'
import { maxTrack } from './music'
import { articles } from './articles'
import type { Env } from './index'

type C = Context<Env>
export const author = 'github:189448188'
export const blogOrigin = (c: C) =>
  new URL(c.req.url).origin === 'http://127.0.0.1:8797'
    ? 'http://127.0.0.1:4378'
    : 'https://moxiao11.github.io'

function validLink(link: string) {
  if (!link) return true
  if (!/^(?:https?:\/\/|\/(?!\/))/.test(link) || /[\\\s\x00-\x1f]/.test(link)) return false
  try {
    const url = new URL(link, 'https://moxiao11.github.io')
    return !url.username && !url.password && ['http:', 'https:'].includes(url.protocol)
  } catch {
    return false
  }
}

function normalizeNow(items: unknown) {
  if (!Array.isArray(items) || items.length < 1 || items.length > 8) return
  const output: { title: string; link: string }[] = []
  for (const row of items) {
    if (typeof row?.title !== 'string' || typeof row.link !== 'string') return
    const title = row.title.trim(),
      link = row.link.trim()
    if (!title || title.length > 60 || link.length > 800 || !validLink(link)) return
    output.push({ title, link })
  }
  return output
}

// Accept only the compact WebP produced by the editor. Never serve an arbitrary MIME type.
function picture(data: unknown): ArrayBuffer | null | undefined {
  if (data === null) return null
  if (typeof data !== 'string' || data.length > 480000) return
  try {
    // Prefer the native decoder. A loop avoids allocating one callback per byte on older runtimes.
    const arrays = Uint8Array as typeof Uint8Array & { fromBase64?: (str: string) => Uint8Array<ArrayBuffer> }
    let bytes: Uint8Array<ArrayBuffer>
    if (arrays.fromBase64) bytes = arrays.fromBase64(data)
    else {
      const raw = atob(data)
      bytes = new Uint8Array(raw.length)
      for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i)
    }
    if (bytes.length < 24) return
    const header = String.fromCharCode(...bytes.subarray(0,16))
    if (!header.startsWith('RIFF') || header.slice(8,15) !== 'WEBPVP8' || ![' ', 'L', 'X'].includes(header[15])) return
    if (new DataView(bytes.buffer).getUint32(4, true) + 8 !== bytes.length) return
    return bytes.buffer
  } catch {
    return
  }
}

export function publishing(
  session: (c: C) => Promise<{ owner: string; label: string } | null>,
  digest: (key: string) => Promise<string>,
  random: () => string,
) {
  const api = new Hono<Env>()
  api.use('*', async (c, next) => {
    const origin = c.req.header('Origin')
    const grant = c.req.method === 'POST'
    const postRead = c.req.path === '/api/blog/posts' || c.req.path.startsWith('/api/blog/posts/')
    const music = /^\/api\/blog\/music(?:\/[^/]+)?$/.test(c.req.path)
    const publicRead =
      (c.req.method === 'GET' &&
        (music || postRead || c.req.path.endsWith('/desk') || c.req.path.includes('/photo/'))) ||
      (music && c.req.method === 'HEAD')
    c.header('Vary', 'Origin')
    if (grant) {
      if (origin !== new URL(c.req.url).origin) return c.json({ error: '请在登录页确认' }, 403)
    } else if (!publicRead || origin) {
      const preview = publicRead && origin === 'http://127.0.0.1:4321'
      if (!preview && origin !== blogOrigin(c)) return c.json({ error: '来源不符' }, 403)
      c.header('Access-Control-Allow-Origin', origin!)
    }
    if (c.req.method === 'OPTIONS') {
      c.header(
        'Access-Control-Allow-Headers',
        music
          ? 'Authorization, Content-Type, X-Track-Title, X-Track-Artist, Range'
          : 'Authorization, Content-Type',
      )
      c.header('Access-Control-Allow-Methods', 'GET, HEAD, PATCH, DELETE')
      return c.body(null, 204)
    }
    await next()
  })
  api.post('/editor', async (c) => {
    if ((await session(c))?.owner !== author) return c.json({ error: '仅限博客作者' }, 403)
    const key = 'mw_' + random()
    const sid = await digest(getCookie(c, 'mg_session')!)
    await c.env.DB.batch([
      c.env.DB.prepare('DELETE FROM blog_editors WHERE expires<=unixepoch()'),
      c.env.DB.prepare('INSERT INTO blog_editors VALUES(?,?,unixepoch()+43200)').bind(
        await digest(key),
        sid,
      ),
    ])
    return c.json({ key })
  })

  api.get('/desk', async (c) => {
    const home = c.req.query('home') === '1'
    const before = Number(c.req.query('before') || Number.MAX_SAFE_INTEGER)
    if (!Number.isSafeInteger(before) || before < 1) return c.json({ error: '页码不正确' }, 400)
    const limit = home ? 3 : 80
    const [state, notes] = await c.env.DB.batch([
      c.env.DB.prepare('SELECT entries,revision FROM blog_now WHERE id=1'),
      c.env.DB.prepare(
        `SELECT id,published AS date,text,mood,revision,photo IS NOT NULL AS photo
        FROM blog_notes WHERE id<? ORDER BY id DESC LIMIT ?`,
      ).bind(before, limit + 1),
    ])
    const { entries, revision } = state.results[0] as { entries: string; revision: number }
    return c.json({
      now: JSON.parse(String(entries)),
      revision,
      notes: notes.results.slice(0, limit),
      more: !home && notes.results.length > limit,
    })
  })
  api.get('/photo/:id', async (c) => {
    const id = Number(c.req.param('id'))
    if (!Number.isSafeInteger(id) || id < 1) return c.notFound()
    const img = await c.env.DB.prepare('SELECT photo FROM blog_notes WHERE id=?')
      .bind(id)
      .first<ArrayBuffer | number[]>('photo')
    if (!img) return c.notFound()
    c.header('Content-Type', 'image/webp')
    c.header('X-Content-Type-Options', 'nosniff')
    c.header('Content-Security-Policy', "default-src 'none'; sandbox")
    // Some D1 bindings return BLOBs as lists of bytes.
    return c.body(img instanceof ArrayBuffer ? img : new Uint8Array(img))
  })

  // Validate both the grant and the live GitHub session on every mutation.
  async function editor(c: C) {
    const key = c.req.header('Authorization')?.match(/^Bearer (mw_[a-f0-9]{64})$/)?.[1]
    if (!key) return
    const hash = await digest(key)
    const ok = await c.env.DB.prepare(
      `SELECT 1 FROM blog_editors e JOIN sessions s ON e.session_digest=s.digest
      WHERE e.digest=? AND e.expires>unixepoch() AND s.expires>unixepoch() AND s.owner=?`,
    )
      .bind(hash, author)
      .first()
    return ok ? hash : undefined
  }
  async function music(c: C) {
    const method = c.req.method
    if ((method === 'PATCH' || method === 'DELETE') && !(await editor(c)))
      return c.json({ error: '请使用作者账号重新登录。' }, 401)
    if (method === 'PATCH') {
      if (c.req.header('Content-Type') !== 'audio/mpeg')
        return c.json({ error: '请选择 MP3 文件。' }, 415)
      const size = Number(c.req.header('Content-Length'))
      if (!Number.isSafeInteger(size) || size < 1) return c.json({ error: '无法读取文件大小。' }, 411)
      if (size > maxTrack) return c.json({ error: '每首歌最多 16 MiB。' }, 413)
    }
    // Only pass range and track metadata. Never forward editor credentials.
    const headers = new Headers()
    for (const name of ['Range', 'X-Track-Title', 'X-Track-Artist']) {
      const value = c.req.header(name)
      if (value) headers.set(name, value)
    }
    const stub = c.env.MUSIC.getByName('blog')
    const response = await stub.fetch(new Request(c.req.raw, { headers }))
    return c.newResponse(response.body, response)
  }
  api.on(['GET', 'PATCH'], '/music', music)
  api.on(['GET', 'DELETE'], '/music/:id', music)

  api.on(['GET', 'DELETE'], '/editor', async (c) => {
    const hash = await editor(c)
    if (!hash) return c.json({ error: '请重新登录' }, 401)
    if (c.req.method === 'DELETE')
      await c.env.DB.prepare('DELETE FROM blog_editors WHERE digest=?').bind(hash).run()
    return c.body(null, 204)
  })

  api.patch('/desk', async (c) => {
    if (!(await editor(c))) return c.json({ error: '作者登录已过期，请重新登录。' }, 401)
    if (!/^application\/json(?:;|$)/i.test(c.req.header('Content-Type') || ''))
      return c.json({ error: '请求格式不正确' }, 415)
    const body = await c.req.json<Record<string, unknown>>().catch(() => null)
    if (!body || typeof body !== 'object') return c.json({ error: '请求格式不正确' }, 400)
    const db = c.env.DB
    const { id, action, revision } = body
    const conflict = () => c.json({ error: '内容已在其他页面更新，请重新打开编辑器再试。' }, 409)
    if (action !== 'create' && !Number.isSafeInteger(revision))
      return c.json({ error: '缺少版本号' }, 400)
    if (action === 'now') {
      const items = normalizeNow(body.items)
      if (!items)
        return c.json(
          { error: '请保留 1 到 8 条近况，每条不超过 60 字。链接可留空，或填写网址、站内路径。' },
          400,
        )
      const updated = await db
        .prepare(
          `UPDATE blog_now SET entries=?,revision=revision+1
        WHERE id=1 AND revision=? RETURNING revision`,
        )
        .bind(JSON.stringify(items), revision)
        .first()
      return updated ? c.json(updated) : conflict()
    }
    if (action !== 'create' && (!Number.isSafeInteger(id) || Number(id) < 1))
      return c.json({ error: '编号不正确' }, 400)
    if (action === 'delete') {
      const deleted = await db
        .prepare('DELETE FROM blog_notes WHERE id=? AND revision=? RETURNING id')
        .bind(id, revision)
        .first()
      return deleted ? c.json(deleted) : conflict()
    }
    if (action !== 'create' && action !== 'edit') return c.json({ error: '操作不正确' }, 400)
    const text = typeof body.text === 'string' ? body.text.trim() : ''
    const mood = typeof body.mood === 'string' ? body.mood.trim() : ''
    if (!text || text.length > 1200 || mood.length > 16)
      return c.json({ error: '正文需填写 1 到 1200 字，心情最多 16 字。' }, 400)
    const changePhoto = Object.hasOwn(body, 'photo')
    const photo = changePhoto ? picture(body.photo) : null
    if (photo === undefined) return c.json({ error: '图片无效或过大，请重新选择。' }, 400)
    if (action === 'create') {
      const req = body.requestId
      if (typeof req !== 'string' || !/^[a-f0-9-]{36}$/.test(req))
        return c.json({ error: '缺少发布编号' }, 400)
      const result = await db
        .prepare(
          `INSERT INTO blog_notes (text,mood,request_id,photo) VALUES(?,?,?,?)
        ON CONFLICT(request_id) DO NOTHING RETURNING id`,
        )
        .bind(text, mood, req, photo)
        .first()
      return c.json(result ?? { duplicate: true })
    }
    const saved = await db
      .prepare(
        `UPDATE blog_notes SET text=?,mood=?,revision=revision+1,
      photo=CASE WHEN ?=1 THEN ? ELSE photo END WHERE id=? AND revision=? RETURNING id,revision`,
      )
      .bind(text, mood, changePhoto ? 1 : 0, photo, id, revision)
      .first()
    return saved ? c.json(saved) : conflict()
  })
  api.route('/', articles(editor, picture))
  return api
}
