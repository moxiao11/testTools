// Only the authenticated blog editor routes can forward mutations to this single-tenant library.
// Store the playlist separately from student accounts, scores, and private submissions.
const blockSize = 1024 * 1024
export const maxTrack = 16 * blockSize
const maxBytes = 256 * blockSize
const maxSongs = 100
const reply = (error: string, status: number) => Response.json({ error }, { status })

export function byteRange(header: string | null, size: number) {
  if (!header) return { first: 0, last: size - 1 }
  const parts = /^bytes=(\d*)-(\d*)$/.exec(header.trim())
  if (!parts || (!parts[1] && !parts[2])) return null
  const start = Number(parts[1])
  const end = Number(parts[2])
  if (!Number.isSafeInteger(start) || !Number.isSafeInteger(end)) return null
  const first = parts[1] ? start : Math.max(0, size - end)
  const last = parts[1] && parts[2] ? Math.min(size - 1, end) : size - 1
  return first > last ? null : { first, last }
}

// Check contiguous Layer III frames. Discard ID3 tags and any trailing non-frame data.
export function mp3Frames(file: Uint8Array<ArrayBuffer>) {
  let offset = 0
  while (file[offset] === 73 && file[offset + 1] === 68 && file[offset + 2] === 51) {
    if (offset + 10 > file.length) return
    let length = 0
    for (let i = offset + 6; i < offset + 10; i++) {
      if (file[i] > 127) return
      length = length * 128 + file[i]
    }
    offset += 10 + length + (file[offset + 3] === 4 && file[offset + 5] & 16 ? 10 : 0)
  }
  const first = offset
  const v1 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]
  const v2 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]
  const rates = [44100, 48000, 32000]
  let frames = 0
  while (offset + 4 <= file.length) {
    const type = file[offset + 1]
    const version = (type >> 3) & 3
    const info = file[offset + 2]
    if (file[offset] !== 255 || (type & 0xe6) !== 0xe2 || version === 1) break
    const rate = rates[(info >> 2) & 3] / (version === 3 ? 1 : version === 2 ? 2 : 4)
    const kbps = (version === 3 ? v1 : v2)[info >> 4]
    if (!rate || !kbps) break
    const length = Math.floor(((version === 3 ? 144000 : 72000) * kbps) / rate) + ((info >> 1) & 1)
    if (offset + length > file.length) break
    offset += length
    frames++
  }
  if (frames < 3 || file.length - offset > 128 * 1024) return
  return file.subarray(first, offset)
}

type Track = { id: string; title: string; artist: string; bytes: number }
function field(req: Request, name: string) {
  try {
    const text = decodeURIComponent(req.headers.get(name) || '').trim()
    if (text.length <= 80 && !/[\x00-\x1f\x7f]/.test(text)) return text
  } catch {}
}

export class MusicLibrary {
  private storage: DurableObjectStorage
  private sql: SqlStorage

  constructor(state: DurableObjectState) {
    this.storage = state.storage
    this.sql = state.storage.sql
    this.sql.exec(`CREATE TABLE IF NOT EXISTS songs (
      id TEXT PRIMARY KEY, title TEXT NOT NULL, artist TEXT NOT NULL, bytes INTEGER NOT NULL,
      hash BLOB NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS blocks (
      song TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,
      seq INTEGER NOT NULL, data BLOB NOT NULL, PRIMARY KEY(song, seq)
    );`)
  }

  private list() {
    const songs = this.sql
      .exec<Track>('SELECT id,title,artist,bytes FROM songs ORDER BY rowid DESC')
      .toArray()
    return Response.json({ songs, maxBytes, maxSongs, maxTrack })
  }
  private async upload(req: Request) {
    const title = field(req, 'X-Track-Title')
    const artist = field(req, 'X-Track-Artist')
    if (!title || artist === undefined) return reply('请填写歌名，歌名和歌手分别不超过 80 字。', 400)
    const bytes = new Uint8Array(await req.arrayBuffer())
    if (bytes.length > maxTrack) return reply('每首歌最多 16 MiB。', 413)
    const track = mp3Frames(bytes)
    if (!track) return reply('没有读到完整的 MP3 音频，请换一个文件。', 415)
    const hash = await crypto.subtle.digest('SHA-256', track)
    // The capacity check and all inserts run without yielding to another writer.
    return this.storage.transactionSync(() => {
      if (this.sql.exec('SELECT 1 FROM songs WHERE hash=?', hash).toArray().length)
        return reply('这首已经在歌单里了。', 409)
      const { count, total } = this.sql
        .exec<{ count: number; total: number }>(
          'SELECT COUNT(*) AS count,coalesce(sum(bytes),0) AS total FROM songs',
        )
        .one()
      if (count >= maxSongs || total + track.length > maxBytes)
        return reply('歌单已满，先移除几首再试。', 409)
      const id = crypto.randomUUID()
      this.sql.exec('INSERT INTO songs VALUES (?,?,?,?,?)', id, title, artist, track.length, hash)
      for (let offset = 0; offset < track.length; offset += blockSize)
        this.sql.exec(
          'INSERT INTO blocks VALUES (?,?,?)',
          id,
          offset / blockSize,
          track.slice(offset, offset + blockSize).buffer,
        )
      return Response.json({ id, title, artist, bytes: track.length }, { status: 201 })
    })
  }
  async fetch(req: Request): Promise<Response> {
    const last = new URL(req.url).pathname.split('/').pop()!
    if (last === 'music') {
      if (req.method === 'GET') return this.list()
      if (req.method === 'PATCH') return this.upload(req)
      return reply('操作不支持。', 405)
    }
    if (!/^[a-f0-9-]{36}$/.test(last)) return reply('歌曲不存在。', 404)
    if (req.method === 'DELETE') {
      this.sql.exec('DELETE FROM songs WHERE id=?', last)
      return new Response(null, { status: 204 })
    }
    if (req.method !== 'GET' && req.method !== 'HEAD') return reply('操作不支持。', 405)
    const song = this.sql.exec<{ bytes: number }>('SELECT bytes FROM songs WHERE id=?', last).toArray()[0]
    if (!song) return reply('歌曲已移除。', 404)
    const size = song.bytes
    const header = req.method === 'GET' ? req.headers.get('Range') : null
    const range = byteRange(header, size)
    if (!range)
      return new Response(null, { status: 416, headers: { 'Content-Range': 'bytes */' + size } })
    const { first, last: end } = range
    const length = end - first + 1
    const headers = new Headers({
      'Content-Type': 'audio/mpeg',
      'Content-Length': String(length),
      'Accept-Ranges': 'bytes',
      'X-Content-Type-Options': 'nosniff',
      'Content-Security-Policy': "default-src 'none'; sandbox",
      'Cache-Control': 'no-store',
    })
    if (header) headers.set('Content-Range', `bytes ${first}-${end}/${size}`)
    if (req.method === 'HEAD') return new Response(null, { headers })
    // Read only the blocks covering the requested byte range.
    const sql = this.sql
    let pos = first
    const stream = new ReadableStream<Uint8Array>({
      pull(controller) {
        const n = Math.floor(pos / blockSize)
        const block = sql
          .exec<{ data: ArrayBuffer }>('SELECT data FROM blocks WHERE song=? AND seq=?', last, n)
          .one().data
        const a = pos - n * blockSize
        const bytes = new Uint8Array(block, a, Math.min(block.byteLength - a, end - pos + 1))
        pos += bytes.length
        controller.enqueue(bytes)
        if (pos > end) controller.close()
      },
    })
    const body = new FixedLengthStream(length)
    stream.pipeTo(body.writable).catch(() => {}) // The browser may cancel a seek in flight.
    return new Response(body.readable, { status: header ? 206 : 200, headers })
  }
}
