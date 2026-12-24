"""HW05: Check nested references, duplicates, negative numbers and long carries."""
import itertools
import random
from copy import deepcopy
from mograde_cases import register

case = register(globals(), 'hw05')


def nested(hw, original, op):
    data = deepcopy(original)
    # Remember all nested references, including empty lists.
    refs = []
    def expected(values):
        children = [(i,v) for i,v in enumerate(values) if isinstance(v,list)]
        refs.append((values,children))
        return [expected(v) if isinstance(v,list) else op(v) for v in values]
    want = expected(data)
    assert hw.deep_map(op,data) is None
    assert data == want
    for parent, children in refs:
        for i,child in children:
            assert parent[i] is child


shapes = [[],[1],[-2,0,2],[[],[1,2],[]],[[],[[],[]]],[1,[2],3,[4],5],
          [[[[[2]]]]],[[1,2],[1,2]],[0,[-1,[0,[-2,3]]],4],[[0.25],-1.5,2.0],
          [[i, [i+1,[]]] for i in range(10)],list(range(-20,21))]
for name, op in [('加一',lambda x:x+1),('平方',lambda x:x*x),('相反数',lambda x:-x),
                 ('归零',lambda x:0),('仿射',lambda x:3*x-7)]:
    for i, values in enumerate(shapes):
        case(1, f'{name}与引用保留 · 结构 {i+1}', nested, values, op)


def odd(hw, values):
    s = ()
    for value in reversed(values):
        s = hw.Link(value,s)
    totals = {sum(t) for n in range(1,len(values)+1) for t in itertools.combinations(values,n)}
    want = sorted(v for v in totals if v%2)
    assert hw.all_odd_sums(s) == want


rng = random.Random(5105)
inputs = [(), (1,), (-1,), (0,), (2,), (1,1), (-1,1), (3,3,3,3), (0,0,1,0), (0,2,4,6),
          (3,1,2,3), (-7,2,4,-1), (-5,-4,-3,-2,-1), tuple(range(-5,6))]
for n in range(3,11):
    for _ in range(10):
        inputs.append(tuple(rng.randint(-10,12) for _ in range(n)))
for values in dict.fromkeys(inputs):
    case(2,'去重与升序 · '+str(values),odd,values)


def digits(hw, a, b):
    x,y = list(map(int,str(a))), list(map(int,str(b)))
    before = y.copy()
    assert hw.adder(x,y) is x
    assert y == before
    assert x == list(map(int,str(a+b)))


numbers = [1,5,9,10,11,90,99,101,909,999,1001,12345]
for a,b in itertools.product(numbers,repeat=2):
    case(3,f'逐位加法 · {a} + {b}',digits,a,b)
for n in [6,12,20,50,100]:
    for a,b in [(10**n-1,1),(1,10**n-1),(10**n-1,10**n-1)]:
        case(3,f'连续进位 · {len(str(a))} 位 + {len(str(b))} 位',digits,a,b)
