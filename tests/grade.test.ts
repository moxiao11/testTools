import test from 'node:test'
import assert from 'node:assert/strict'
import { equal, grade, isProblem, readReference, problems, version } from '../worker/grade'

test('六题共 23 个检查点，只接受已知题目', () => {
  assert.equal(Object.values(problems).reduce((n, x) => n+x, 0),23)
  assert.ok(isProblem('softmax_loss'))
  for(const invalid of ['constructor','__proto__','',null,[]]) assert.ok(!isProblem(invalid))
})

test('数值误差、形状与类型独立检查',()=>{
  assert.ok(equal(3.00001, 3))
  assert.ok(!equal(3.01, 3))
  assert.ok(!equal('3', 3))
  assert.ok(!equal(null, 0))
  assert.ok(!equal(Infinity, 1))
  assert.ok(!equal(NaN, 1))
  assert.ok(!equal([1,2], [[1,2]]))
  assert.ok(!equal([1,2], {array:[1,2]}))
  assert.ok(!equal({type:'float'}, {type:'int'}))
  assert.ok(!equal({type:'float', extra:1}, {type:'float'}))
  assert.ok(equal({array:[1,2]}, {array:[1,2]}))
})

test('MNIST 维度和标签精确比较，范数允许误差',()=>{
  const expected=[{type:'a'},{type:'b'},[20000,3],[20000],7,{array:[1,2]}]
  const actual=[{type:'a'},{type:'b'},[20001,3],[20000],7.0001,{array:[1,2.0001]}]
  assert.deepEqual(grade('parse_mnist',actual,expected),{
    checks:[true,true,false,true,true,false],passed:4,total:6
  })
})

test('拒绝损坏、缺失与版本错误的基准',()=>{
  const answers=Object.fromEntries(Object.entries(problems).map(([name,n])=>[name,Array(n).fill(0)]))
  const secret=JSON.stringify({version,answers})
  assert.deepEqual(readReference(secret),answers)
  assert.equal(readReference(secret.replace(version,'old')),null)
  answers.add.pop()
  assert.equal(readReference(JSON.stringify({version,answers})),null)
  assert.equal(readReference('bad json'),null)
  assert.equal(readReference(),null)
})
