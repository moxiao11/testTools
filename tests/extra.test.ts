import test from 'node:test'
import assert from 'node:assert/strict'
import catalog from '../worker/extra.json'
import { extraInfo, extraResult } from '../worker/extra'
import { courses } from '../worker/course'
import { version } from '../worker/grade'

test('各加测组按用例核对形状和数值，单项错误不牵连其余项', () => {
  for (const [hw, suite] of Object.entries(catalog)) {
    const info = extraInfo(hw)!
    assert.ok(info)
    assert.notEqual(info.version, hw === 'hw0' ? version : courses[hw].version)
    assert.equal(JSON.stringify(info).includes('expected'),false)
    for (const [id,group] of Object.entries(suite.groups)) {
      const expected = group.cases.map(c=>c.expected)
      const total = expected.length
      assert.ok(total)
      assert.equal(info.problems[id],total)
      const grade = (values:unknown[])=>extraResult(hw,suite.version,id,values)
      assert.equal(grade(expected)?.passed,total)
      assert.equal(grade(expected.slice(1)),undefined)
      for (let i=0;i<total;i++){
        for (const wrong of [null, [expected[i]], true, '0', Number.NaN]){
          const result = grade(expected.map((v,j)=>i===j?wrong:v))!
          assert.equal(result.passed,total-1)
          assert.equal(result.checks[i],false)
        }
      }
    }
  }
})

test('拒绝原题版本、跨作业版本、未知组名和客户端自行上报通过数量',()=>{
  const v = extraInfo('hw0')!.version
  for (const key of ['toString','constructor','__proto__','hw5']) {
    assert.equal(extraInfo(key), undefined)
    assert.equal(extraResult('hw0',v,key,[]),undefined)
  }
  assert.equal(extraResult('hw1',v,'forward',[1,2,3]),undefined)
  assert.equal(extraResult('hw0',version,'add',[1,2,3]),undefined)
  assert.equal(extraResult('hw0',v,'add',{passed:3}),undefined)
})
