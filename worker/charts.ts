import { Hono } from 'hono'
import type { Env } from './index'

// Only public chart pages are consulted. Discard everything but display metadata.
const charts = [
  ['3778678', '热歌榜'],
  ['3779629', '新歌榜'],
  ['19723756', '飙升榜'],
  ['2884035', '原创榜'],
] as const

type Track = { id: string; title: string; artist: string; rank: number }
export function readChart(source: string): Track[] {
  const raw = source.match(
    /<textarea\b[^>]*\bid=["']song-list-pre-data["'][^>]*>([\s\S]*?)<\/textarea>/i,
  )?.[1]
  if (!raw) return []
  const songs = JSON.parse(raw)
  if (!Array.isArray(songs)) return []
  const out: Track[] = []
  const clean = (s: unknown) =>
    typeof s === 'string'
      ? s
          .replace(/[\r\n\t]+/g, ' ')
          .trim()
          .slice(0, 100)
      : ''
  for (const [i, entry] of songs.slice(0, 200).entries()) {
    if (!Number.isSafeInteger(entry?.id) || entry.id <= 0 || !clean(entry.name)) continue
    const artist = Array.isArray(entry.artists)
      ? entry.artists
          .slice(0, 4)
          .map((a: { name?: string }) => clean(a?.name))
          .filter(Boolean)
          .join(' / ')
      : ''
    out.push({ id: String(entry.id), title: clean(entry.name), artist, rank: i + 1 })
  }
  return out
}

async function getChart([id, name]: (typeof charts)[number]) {
  const response = await fetch('https://music.163.com/discover/toplist?id=' + id, {
    headers: { Accept: 'text/html' },
    redirect: 'manual',
    signal: AbortSignal.timeout(7500),
  })
  if (!response.ok || !response.headers.get('content-type')?.includes('text/html')) return
  const tracks = readChart(await response.text())
  if (tracks.length) return { id, name, tracks }
}

export const radio = new Hono<Env>()
radio.get('/charts', async (c) => {
  c.header('Access-Control-Allow-Origin', '*')
  const cacheKey = new Request(new URL('/api/radio/charts', c.req.url))
  const cache = await caches.open('chart-metadata')
  const cached = await cache.match(cacheKey)
  if (cached) return cached
  const items = (
    await Promise.all(charts.map((chart) => getChart(chart).catch(() => undefined)))
  ).filter(Boolean)
  if (!items.length) return c.json({ error: '榜单暂时无法加载' }, 503)
  const headers = {
    'Access-Control-Allow-Origin': '*',
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': items.length === charts.length ? 'public, max-age=10800' : 'public, max-age=900',
  }
  const result = new Response(JSON.stringify({ charts: items, updated: Date.now() }), { headers })
  c.executionCtx.waitUntil(cache.put(cacheKey, result.clone()))
  return result
})
