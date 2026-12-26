import test from 'node:test'
import assert from 'node:assert/strict'
import { readChart } from '../worker/charts'

test('公开榜单只提取歌名、歌手、歌曲编号和原始排名', () => {
  const rows = [
    null,
    { id: 32, name: ' 雨后  ', artists: [{ name: '小林' }, { name: '小周' }], other: 'discard' },
    { id: 33, name: '校园', artists: [] },
    { id: 'no', name: 'bad' },
    { id: 9, name: '' },
  ]
  const source = `<textarea id="song-list-pre-data" style="display:none;">${JSON.stringify(rows)}</textarea>`
  assert.deepEqual(readChart(source), [
    { id: '32', title: '雨后', artist: '小林 / 小周', rank: 2 },
    { id: '33', title: '校园', artist: '', rank: 3 },
  ])
  assert.deepEqual(readChart('<html>unexpected page</html>'), [])
})
