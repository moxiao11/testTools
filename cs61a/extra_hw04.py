"""HW04: Use fresh data structures and allow multiple optimal knapsacks."""
import itertools
import random
from mograde_cases import register

case = register(globals(), 'hw04')


def mobile(hw, spec, mass, balanced):
    def make(item):
        if isinstance(item,int):
            return hw.Planet(item)
        a,x,b,y = item
        return hw.Mobile(hw.Arm(a,make(x)),hw.Arm(b,make(y)))
    m = make(spec)
    assert hw.total_mass(m) == mass
    assert hw.balanced(m) is balanced


for a in [1,2,3,6,11,23]:
    left = (1,2*a,2,a)
    wrong = (2,2*a,1,a)
    for label, spec, mass, ok in [
        ('行星',a,a,True),
        ('臂长相异',left,3*a,True),
        ('左右反转',(2,a,1,2*a),3*a,True),
        ('质量相同但力臂不同',(2,a,1,a),2*a,False),
        ('总质量相同且子结构平衡',(1,left,1,3*a),6*a,True),
        ('左子结构失衡',(1,wrong,1,left),6*a,False),
        ('右子结构失衡',(1,left,1,wrong),6*a,False),
        ('深层力矩相等',(2,left,1,(1,left,1,left)),9*a,True),
        ('深层局部失衡',(2,left,1,(1,left,1,wrong)),9*a,False)]:
        case(1, f'{label} · 单位质量 {a}', mobile, spec, mass, ok)


def interleave(hw, left, right):
    def linked(values):
        tail = ()
        for x in reversed(values):
            tail = hw.Link(x,tail)
        return tail
    s,t = linked(left),linked(right)
    result = hw.interleave(s,t)
    expected = [xs[i] for i in range(max(len(left),len(right))) for xs in (left,right) if i<len(xs)]
    assert result == linked(expected)
    assert s == linked(left) and t == linked(right)


samples = [[],[0],['a','b'],[1,1,1],[-1,2,-3,4],[False,True],list(range(12))]
for i,x in enumerate(samples):
    for j,y in enumerate(samples):
        case(2, f'交错与原链表保留 · 样本 {i+1}/{j+1} · 长度 {len(x)}/{len(y)}', interleave,x,y)


def bag(hw, data, capacity):
    items = [hw.Treasure(str(i),w,v) for i,(w,v) in enumerate(data)]
    # Enumerate small inputs and compare values without forcing a particular optimal path.
    feasible = (subset for n in range(len(items)+1) for subset in itertools.combinations(items,n)
                if sum(x.weight for x in subset) <= capacity)
    best = max(sum(x.worth for x in subset) for subset in feasible)
    result = hw.knapsack(list(items),capacity)
    taken = []
    while isinstance(result,hw.Link):
        taken.append(result.first)
        assert len(taken)<=len(items)
        result = result.rest
    assert result == ()
    indices = [items.index(x) for x in taken]
    assert indices == sorted(set(indices))
    assert sum(x.weight for x in taken)<=capacity
    assert sum(x.worth for x in taken)==best


rng = random.Random(4107)
bags = [[],[(3,7)],[(2,3),(2,3),(4,6)],[(4,7),(3,6),(2,5)],[(5,20),(2,7),(4,18),(1,3)]]
bags += [[(rng.randint(1,7),rng.randint(1,25)) for _ in range(n)] for n in range(3,10)]
for i,items in enumerate(bags):
    for limit in sorted({0,1,3,4,5,7,10,sum(w for w,_ in items)}):
        case(3,f'背包样本 {i+1} · 容量 {limit}',bag,items,limit)


def berries(hw, labels):
    branches = [hw.Tree(labels[i],[hw.Tree(x) for x in labels[i+1:i+4]]) for i in range(1,len(labels),4)]
    assert hw.berry_finder(hw.Tree(labels[0],branches)) is ('berry' in labels)


for n in [1,2,4,6,10,17]:
    for position in range(-1,n):
        values = (['Berry','berry pie','strawberry','',42]*4)[:n]
        if position>=0:
            values[position] = 'berry'
        label = '无匹配' if position<0 else f'第 {position+1} 个节点命中'
        case(4,f'{n} 个节点 · {label}',berries,values)


def paths(hw, values, width):
    nodes = [hw.Tree(x) for x in values]
    sums = [values[0]]
    for i, child in enumerate(nodes[1:]):
        parent = i//width
        nodes[parent].branches.append(child)
        sums.append(sums[parent]+child.label)
    assert hw.max_path_sum(nodes[0]) == max(sums)


for x in [-12,0,4]:
    case(5,f'单节点 · {x}',paths,[x],1)
for width in [1,2,3,5]:
    for i,values in enumerate([[-6,-2,-5,-9,-3,-7],[3,1,-9,0,-5,-2],[-4,0,-1,6,-3,9,10,7],
                                *[[rng.randint(-20,14) for _ in range(n)] for n in range(7,40,3)]]):
        case(5,f'路径可提前结束 · 分支数 {width} · 样本 {i+1}',paths,values,width)
