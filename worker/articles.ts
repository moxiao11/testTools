import { Hono, type Context } from 'hono'
import type { Env } from './index'

type C = Context<Env>
type Article = {
  title: string
  summary: string
  section: string
  course: string
  date: string
  tags: string[]
  body: string
  cover: string
  images: string[]
}
type Stored = {
  id: string
  revision: number
  modified: number
  draft: string
  live?: string
  published?: number
  public_revision?: number
}

const idPattern = /^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/
const imagePattern = /!\[(?:\\.|[^\]\\\r\n])*\]\(\s*<?attach\/([0-9a-f-]{36})\.webp>?(?=\s|\))/g
const sections = new Set(['campus', 'contests', 'research', 'courses'])

function parseArticle(input: unknown, publishing: boolean): Article | string {
  if (!input || typeof input !== 'object' || Array.isArray(input)) return '没有收到文章内容。'
  const item = input as Record<string, unknown>
  const plain = (name: string) => (typeof item[name] === 'string' ? item[name].trim() : '')
  const title = plain('title'),
    summary = plain('summary'),
    section = plain('section'),
    date = plain('date')
  const course = section === 'courses' ? plain('course') : ''
  const cover = plain('cover')
  const body = typeof item.body === 'string' ? item.body.replace(/\r\n?/g, '\n') : ''
  if (!sections.has(section)) return '请选择一个栏目。'
  if (section === 'courses' && !/^[a-z0-9][a-z0-9-]{0,47}$/.test(course)) return '请选择所属课程。'
  const when = new Date(date + 'T00:00:00Z')
  if (!/^\d{4}-\d\d-\d\d$/.test(date) || !Number.isFinite(+when) || when.toISOString().slice(0, 10) !== date)
    return '请检查文章日期。'
  if (title.length > 100 || /[\r\n]/.test(title)) return '标题最多 100 字，只能写一行。'
  if (summary.length > 200) return '摘要最多 200 字。'
  if (body.length > 100000 || new TextEncoder().encode(body).byteLength > 300000)
    return '正文太长了，请拆成几篇文章。'
  if (publishing && (!title || !body.trim())) return '请写好标题和正文再发布。'
  if (!title && !body.trim() && !cover && !summary) return '先写点东西吧。'
  if (!Array.isArray(item.tags) || item.tags.some((v) => typeof v !== 'string' || v.trim().length > 16))
    return '每个标签最多 16 字。'
  const tags = [...new Set((item.tags as string[]).map((v) => v.trim()).filter(Boolean))]
  if (tags.length > 5) return '一篇文章最多 5 个标签。'
  const images = new Set<string>()
  if (cover) images.add(cover)
  for (const m of body.matchAll(imagePattern)) images.add(m[1])
  if ([...images].some((id) => !idPattern.test(id)) || images.size > 8) return '每篇最多 8 张配图，含封面。'
  return { title, summary, section, course, date, tags, body, cover, images: [...images] }
}

function snippet(body: string) {
  const line = body
    .slice(0, 2400)
    .replace(/```[\s\S]*?(?:```|$)/g, '')
    .replace(/^\s*(?:#{1,6}\s|:::).*$/gm, '')
    .replace(/!\[[^\]\n]*\]\([^)\n]*\)/g, '')
    .replace(/\[([^\]\n]+)\]\([^)\n]*\)/g, '$1')
    .replace(/[*`~>]/g, '')
    .replace(/\s+/g, ' ')
    .trim()
  const chars = Array.from(line)
  return chars.slice(0, 88).join('') + (chars.length > 88 ? '…' : '')
}

function imageResponse(c: C, value: ArrayBuffer) {
  c.header('Content-Type', 'image/webp')
  c.header('X-Content-Type-Options', 'nosniff')
  c.header('Content-Security-Policy', "default-src 'none'; sandbox")
  return c.body(value)
}

export function articles(
  editor: (c: C) => Promise<string | undefined>,
  picture: (value: unknown) => ArrayBuffer | null | undefined,
) {
  const api = new Hono<Env>()
  const missing = (c: C) => c.json({ error: '文章不存在或暂未发布。' }, 404)
  const conflict = (c: C) =>
    c.json({ error: '另一处已经保存了更新。你的内容还在本机，请先备份或另存为新文章。' }, 409)
  const invalid = (c: C, message: string) => c.json({ error: message }, 400)

  // Read public snapshots only. Even index searches never touch the current draft.
  api.get('/posts', async (c) => {
    const cursor = c.req.query('after') ?? ''
    if (cursor && !idPattern.test(cursor)) return invalid(c, '无效的分页参数。')
    const full = c.req.query('full') === '1'
    const limit = full ? 12 : 80
    const field = full ? 'live' : "json_remove(live,'$.body','$.images')"
    const { results } = await c.env.DB.prepare(
      `SELECT id,published, public_revision AS revision,${field} AS doc
      FROM blog_articles WHERE live IS NOT NULL AND id>? ORDER BY id LIMIT ?`,
    )
      .bind(cursor, limit + 1)
      .all<{ id: string; published: number; revision: number; doc: string }>()
    const posts = results.slice(0, limit).map(({ doc, ...meta }) => ({ ...JSON.parse(doc), ...meta }))
    return c.json({ posts, after: results.length > limit ? posts.at(-1).id : null })
  })
  api.get('/posts/:id', async (c) => {
    const id = c.req.param('id')
    if (!idPattern.test(id)) return missing(c)
    const row = await c.env.DB.prepare(
      'SELECT live,published,public_revision FROM blog_articles WHERE id=? AND live IS NOT NULL',
    )
      .bind(id)
      .first<Stored>()
    if (!row?.live) return missing(c)
    return c.json({
      ...JSON.parse(row.live),
      id,
      revision: row.public_revision,
      published: row.published,
    })
  })
  api.get('/posts/:id/image/:image', async (c) => {
    const { id, image } = c.req.param()
    if (!idPattern.test(id) || !idPattern.test(image)) return missing(c)
    const value = await c.env.DB.prepare(
      `SELECT i.photo FROM blog_articles a
      JOIN blog_article_images i ON i.article=a.id
      WHERE a.id=? AND a.live IS NOT NULL AND i.name=? AND i.name IN (SELECT value FROM json_each(a.live,'$.images'))`,
    )
      .bind(id, image)
      .first<string>('photo')
    const bytes = picture(value)
    return bytes ? imageResponse(c, bytes) : missing(c)
  })
  api.use('/studio/*', async (c, next) => {
    if (!(await editor(c))) return c.json({ error: '请用博客作者的 GitHub 账号登录。' }, 401)
    await next()
  })
  api.get('/studio/list', async (c) => {
    const cursor = c.req.query('after') ?? ''
    if (cursor && !idPattern.test(cursor)) return invalid(c, '无效的分页参数。')
    const { results } = await c.env.DB.prepare(
      `SELECT id,revision,modified,published,public_revision,
      json_remove(draft,'$.body','$.images') AS doc FROM blog_articles WHERE id>? ORDER BY id LIMIT 81`,
    )
      .bind(cursor)
      .all<{ id: string; revision: number; modified: number; doc: string }>()
    const posts = results.slice(0, 80).map(({ doc, ...meta }) => ({ ...JSON.parse(doc), ...meta }))
    return c.json({ posts, after: results.length > 80 ? posts.at(-1).id : null })
  })
  api.get('/studio/:id', async (c) => {
    const id = c.req.param('id')
    if (!idPattern.test(id)) return missing(c)
    const row = await c.env.DB.prepare(
      'SELECT id,draft,revision,published,public_revision,modified FROM blog_articles WHERE id=?',
    )
      .bind(id)
      .first<Stored>()
    if (!row) return missing(c)
    const { draft, ...meta } = row
    return c.json({ ...JSON.parse(draft), ...meta })
  })
  api.get('/studio/:id/image/:image', async (c) => {
    const { id, image } = c.req.param()
    if (!idPattern.test(id) || !idPattern.test(image)) return missing(c)
    const value = await c.env.DB.prepare('SELECT photo FROM blog_article_images WHERE article=? AND name=?')
      .bind(id, image)
      .first<string>('photo')
    const bytes = picture(value)
    return bytes ? imageResponse(c, bytes) : missing(c)
  })

  api.patch('/studio/:id', async (c) => {
    const id = c.req.param('id')
    if (!idPattern.test(id)) return invalid(c, '文章编号无效。')
    if (!/^application\/json(?:;|$)/i.test(c.req.header('Content-Type') || ''))
      return c.json({ error: '请提交 JSON 格式的文章。' }, 415)
    const data = await c.req.json<Record<string, unknown>>().catch(() => null)
    if (!data || typeof data !== 'object') return invalid(c, '文章格式无效。')
    const { action, revision, requestId } = data
    if (
      typeof revision !== 'number' ||
      !Number.isSafeInteger(revision) ||
      revision < 0 ||
      typeof requestId !== 'string' ||
      !idPattern.test(requestId)
    )
      return invalid(c, '缺少保存版本或请求编号。')
    const db = c.env.DB
    const meta = 'id,revision,modified,published,public_revision'
    const current = await db
      .prepare(`SELECT ${meta}, write_id FROM blog_articles WHERE id=?`)
      .bind(id)
      .first<Stored & { write_id: string }>()
    if (current?.write_id === requestId) {
      const { write_id, ...rest } = current
      return c.json(rest)
    }
    if ((current?.revision ?? 0) !== revision) return conflict(c)
    if (action === 'delete') {
      if (!current) return missing(c)
      if (current.published) return invalid(c, '请先撤回已发布的文章。')
      const deleted = await db
        .prepare('DELETE FROM blog_articles WHERE id=? AND revision=? AND live IS NULL RETURNING id')
        .bind(id, revision)
        .first()
      return deleted ? c.json(deleted) : conflict(c)
    }
    const changed = Date.now()
    const cleanup = db
      .prepare(
        `DELETE FROM blog_article_images WHERE article=? AND name NOT IN (
      SELECT value FROM blog_articles, json_each(draft,'$.images') WHERE blog_articles.id=?
      UNION SELECT value FROM blog_articles, json_each(live,'$.images') WHERE blog_articles.id=?
    )`,
      )
      .bind(id, id, id)
    if (action === 'withdraw' || action === 'revert') {
      if (!current?.published) return missing(c)
      const fields =
        action === 'withdraw'
          ? 'live=NULL,published=NULL,public_revision=NULL'
          : "draft=json_set(live,'$.mode',coalesce(json_extract(draft,'$.mode'),'source')),public_revision=revision+1"
      const [updated] = await db.batch([
        db
          .prepare(
            `UPDATE blog_articles SET ${fields},revision=revision+1,modified=?,write_id=? WHERE id=? AND revision=? AND live IS NOT NULL RETURNING ${meta}`,
          )
          .bind(changed, requestId, id, revision),
        cleanup,
      ])
      return updated.results[0] ? c.json(updated.results[0]) : conflict(c)
    }
    if (action !== 'save' && action !== 'publish') return invalid(c, '无法识别这项操作。')
    const publish = action === 'publish'
    const article = parseArticle(data.article, publish)
    if (typeof article === 'string') return invalid(c, article)
    const supplied = data.files ?? {}
    if (
      !supplied ||
      typeof supplied !== 'object' ||
      Array.isArray(supplied) ||
      Object.keys(supplied).some((k) => !article.images.includes(k))
    )
      return invalid(c, '图片与文章不匹配。')
    const existing =
      current && article.images.length
        ? new Set(
            (
              await db
                .prepare('SELECT name FROM blog_article_images WHERE article=?')
                .bind(id)
                .all<{ name: string }>()
            ).results.map((row) => row.name),
          )
        : new Set<string>()
    const files = []
    for (const key of article.images) {
      if (existing.has(key)) continue
      // D1 expands binary parameters into per-byte arrays. Keep the validated transport encoding instead.
      const encoded = (supplied as Record<string, unknown>)[key]
      if (typeof encoded !== 'string' || !picture(encoded)) return invalid(c, '图片缺失或过大，请重新插入。')
      files.push({ key, encoded })
    }
    // Keep the editor mode and the unfilled summary in the working copy only.
    const mode = data.mode === 'rich' ? 'rich' : 'source'
    const doc = JSON.stringify({ ...article, mode })
    const live = publish
      ? JSON.stringify({ ...article, summary: article.summary || snippet(article.body) })
      : null
    const posted = publish ? (current?.published ?? changed) : null
    const change = current
      ? db
          .prepare(
            `UPDATE blog_articles SET draft=?,modified=?,revision=revision+1,write_id=?,
        live=coalesce(?,live),published=coalesce(?,published),public_revision=coalesce(?,public_revision)
        WHERE id=? AND revision=? RETURNING ${meta}`,
          )
          .bind(doc, changed, requestId, live, posted, publish ? revision + 1 : null, id, revision)
      : db
          .prepare(
            `INSERT INTO blog_articles(id,draft,modified,revision,write_id,live,published,public_revision)
        VALUES(?,?,?,1,?,?,?,?) ON CONFLICT(id) DO NOTHING RETURNING ${meta}`,
          )
          .bind(id, doc, changed, requestId, live, posted, publish ? 1 : null)

    // Bind files to the transaction that won the revision check. Never replace a live image in place.
    const insert = files.map(({ key, encoded }) =>
      db
        .prepare(
          `INSERT INTO blog_article_images(article,name,photo)
      SELECT id,?,? FROM blog_articles WHERE id=? AND write_id=? ON CONFLICT(article,name) DO NOTHING`,
        )
        .bind(key, encoded, id, requestId),
    )
    const [saved] = await db.batch([change, ...insert, cleanup])
    return saved.results[0] ? c.json(saved.results[0]) : conflict(c)
  })
  return api
}
