import test from 'node:test'
import assert from 'node:assert/strict'
import { courseFor, courses, totals, publicResult } from '../worker/course'

test('HW1–4 的 44 个提交项与 2028 个公开用例', () => {
  assert.deepEqual(Object.values(courses).map(c=>Object.keys(c.groups).length), [6,19,9,10])
  let cases = 0
  for (const [hw, course] of Object.entries(courses)) {
    for (const [problem, group] of Object.entries(course.groups)) {
      assert.match(course.files[group.file], /^[0-9a-f]{64}$/)
      const rows = Object.values(group.tests).map(n=>[n,0,0])
      const total = totals(course)[problem]
      const check = () => publicResult(hw, course.version, problem, rows)
      cases += rows.reduce((sum,[n])=>sum+n,0)
      assert.equal(check()?.passed, total)
      rows[0][0]--
      assert.equal(check(), undefined)
      rows[0][1]++
      assert.equal(check()?.passed, total-1)
      rows.pop()
      assert.equal(check(), undefined)
    }
  }
  assert.equal(cases, 2028)
})

test('拒绝跨作业提交、未知题目、负数、非整数、伪造跳过', () => {
  for (const bad of ['__proto__','constructor','hw0','hw5',null]) assert.equal(courseFor(bad), undefined)
  const hw1 = courses.hw1.version
  assert.equal(publicResult('hw2',hw1,'init',Array(4).fill([1,0,0])),undefined)
  assert.equal(publicResult('hw1',hw1,'constructor',[]),undefined)
  for (const row of [[2,-1,0],[.5,.5,0],[0,0,1],[1,0],null,'1']) {
    assert.equal(publicResult('hw1',hw1,'topo_sort',[row]),undefined)
  }
  assert.equal(publicResult('hw3',courses.hw3.version,'ndarray_cuda_matmul',[[0,0,10]]),undefined)
})

test('HW4 的可选 GPU 用例不替代 CPU 用例', () => {
  const submit = (row:number[]) => publicResult('hw4',courses.hw4.version,'ptb',[row])
  assert.equal(submit([8,0,8])?.passed,1)
  assert.equal(submit([7,1,8])?.passed,0)
  assert.equal(submit([0,0,16]),undefined)
  assert.equal(submit([16,0,0])?.passed,1)
})
