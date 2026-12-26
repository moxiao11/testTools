import { test } from 'node:test'
import assert from 'node:assert/strict'
import { byteRange, mp3Frames } from '../worker/music'

test('播放器支持从头、拖动进度、末尾及跨分块读取，拒绝无效范围', () => {
  const size = 2000000
  assert.deepEqual(byteRange(null, size), { first: 0, last: size - 1 })
  assert.deepEqual(byteRange('bytes=1048575-1048588', size), { first: 1048575, last: 1048588 })
  assert.deepEqual(byteRange('bytes=-5', size), { first: size - 5, last: size - 1 })
  assert.deepEqual(byteRange('bytes=30-', size), { first: 30, last: size - 1 })
  assert.deepEqual(byteRange('bytes=2-3000000', size), { first: 2, last: size - 1 })
  for (const bad of ['items=3-5', 'bytes=-', 'bytes=7-2', 'bytes=1-4,6-9', 'bytes=-0', 'bytes=2000000-'])
    assert.equal(byteRange(bad, size), null)
})

test('拒绝伪装为 MP3 的文件，去掉头尾标签，支持可变帧长', () => {
  const tag = [73, 68, 51, 3, 0, 0, 0, 0, 0, 3, 65, 66, 67]
  const bytes = new Uint8Array(tag.length + 417 + 418 + 417 + 128)
  bytes.set(tag)
  let offset = tag.length
  for (const pad of [0, 1, 0]) {
    bytes.set([255, 251, 144 + 2 * pad, 0], offset)
    offset += 417 + pad
  }
  bytes.set([84, 65, 71], offset)
  assert.deepEqual(mp3Frames(bytes), bytes.subarray(tag.length, offset))
  assert.equal(mp3Frames(bytes.slice(0, 900)), undefined)
  assert.equal(mp3Frames(new Uint8Array([73, 68, 51])), undefined)
  assert.equal(mp3Frames(new TextEncoder().encode('hello world')), undefined)
  bytes[6] = 255
  assert.equal(mp3Frames(bytes), undefined)
})
