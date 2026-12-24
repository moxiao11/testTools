"""生成可被原课 grader 直接运行的 Gleam 加测，不依赖学生的实现。"""
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from math import isqrt
import random

HERE = Path(__file__).resolve().parent


def emit(hw, imports, groups):
    lines = ['//// MoGrade · 本地加测。由 generate_gleam.py 生成。',
             'import grader.{question, check}', imports,'','pub fn main() {','  grader.main([']
    for q,tests in groups.items():
        lines.append(f'    question("q{q}", 0, [')
        for i,(label,expr) in enumerate(tests,1):
            lines += [f'      // {label}',f'      check("q{q}_{i:03d}", fn() {{ {expr} }}),']
        lines.append('    ]),')
    lines += ['  ])','}']
    (HERE/f'extra_{hw}.gleam').write_text('\n'.join(lines)+'\n')


def programming():
    g = defaultdict(list)
    for base in [-3,-2,-1,0,1,2,3,5]:
        for exp in [0,1,2,3,4,7,8,11,16,21]:
            if base==exp==0:
                continue
            g[1].append((f'乘方 · 底数 {base} · 指数 {exp}',f'assert pow({base}, {exp}) == {base**exp}'))
    for base,exp in [(0,1_000_000),(-1,10_000_001),(-1,10_000_000),(2,50)]:
        g[1].append((f'大指数 · 底数 {base} · 指数 {exp}',f'assert pow({base}, {exp}) == {base**exp}'))
    for n in [*range(2,42),49,77,81,91,97,121,143,169,289,361,437,529,841,899,997,1024,2025]:
        factor = next(k for k in range(2,n+1) if n%k==0)
        g[2].append((f'最小因数 · {n}',f'assert smallest_factor({n}) == {factor}'))
    for a,b in [(-11,-10),(-10,-2),(-5,0),(-4,6),(2,4),(3,12),(10,31),(1,2)]:
        for label,key,f in [('递增','x',lambda x:x),('递减','0 - x',lambda x:-x),
                            ('平方','x * x',lambda x:x*x),('绝对值','int.absolute_value(x)',abs),
                            ('并列','int.absolute_value(x) % 3',lambda x:abs(x)%3),
                            ('常量','0',lambda x:0)]:
            k = min(range(a,b),key=f)
            param = 'x' if key!='0' else '_'
            g[3].append((f'区间 [{a},{b}) · {label}',f'assert min({a}, {b}, fn({param}) {{ {key} }}) == {k}'))
    for n in sorted({k*k+offset for k in [1,2,3,4,5,8,13,19,25,31] for offset in [-1,0,1,k,k+1] if k*k+offset>0}):
        k = isqrt(n)
        nearest = min([k,k+1],key=lambda x:abs(n-x*x))
        g[3].append((f'最接近平方 · {n}',f'assert sqrt({n}) == {nearest}'))
    for n in range(6):
        for xs in product([0,1], repeat=n):
            valid = xs[::2] == xs[1::2]
            g[4].append((f'相邻匹配 · {list(xs)}',f'assert pairs({list(xs)}) == {valid}'))
    for text,want in [('["x","x","y","y"]',True),('[False,True,True,False]',False),
                      ('[[1],[1],[],[]]',True),('[[1],[2]]',False),('[1,1,2,2,3,3,4,5]',False)]:
        g[4].append(('泛型与长列表 · '+text,f'assert pairs({text}) == {want}'))
    rng = random.Random(7107)
    ordered = [[],[-1],[0,0],[3,3,3],[-4,-2,0,2],[4,1,2,3],[0,2,2,4],[8,-3,1,-2,-1,0,4]]
    while len(g[5])<80:
        xs = ordered.pop(0) if ordered else [rng.randint(-9,9) for _ in range(rng.randint(4,10))]
        # 仅选取最长子序列按值唯一的数据。
        for n in range(len(xs),-1,-1):
            best = {t for t in combinations(xs,n) if all(a<b for a,b in zip(t,t[1:]))}
            if best:
                break
        if len(best)==1:
            item = (f'严格递增 · {xs}',f'assert longest_increasing({xs}) == {list(best.pop())}')
            if item not in g[5]:
                g[5].append(item)
    emit('hw07','import gleam/int\nimport hw07.{pow, smallest_factor, min, sqrt, pairs, longest_increasing}',g)


def interpreters():
    g = defaultdict(list)
    for n in [-1234,-1,0,42,10001]:
        g[1].append((f'整数转字符串 · {n}',f'assert to_string(N({n})) == "{n}"'))
        g[2].append((f'常量求值 · {n}',f'assert eval(N({n}), dict.new()) == Ok({n})'))
    for v in 'abmnxyz':
        g[1].append((f'变量名 · {v}',f'assert to_string(Var("{v}")) == "{v}"'))
        g[2].append((f'缺少绑定 · {v}',f'assert eval(Var("{v}"), dict.new()) == Error(NameNotFound("{v}"))'))
    ops = dict(Add=('+',lambda a,b:a+b), Sub=('-',lambda a,b:a-b),
               Mul=('*',lambda a,b:a*b), Div=('/',lambda a,b:int(a/b) if b else 0))
    env = 'dict.from_list([#("x", 7), #("y", 3)])'
    for op,(symbol,f) in ops.items():
        for a,b in [(-7,3),(0,4),(7,0),(0,0),(2,-3),(-12,-4),(13,2),(6,6)]:
            expr = f'Binary({op}, N({a}), N({b}))'
            name = f'({a} {symbol} {b})'
            g[1].append((f'括号与空格 · {name}',f'assert to_string({expr}) == "{name}"'))
            g[2].append((f'整数计算 · {name}',f'assert eval({expr}, dict.new()) == Ok({f(a,b)})'))
        for inner,(sym,h) in ops.items():
            expr = f'Binary({op}, Binary({inner}, Var("x"), N(2)), Binary({inner}, N(4), Var("y")))'
            name = f'((x {sym} 2) {symbol} (4 {sym} y))'
            g[1].append((f'嵌套 · {name}',f'assert to_string({expr}) == "{name}"'))
            g[2].append((f'嵌套 · {name}',f'assert eval({expr}, {env}) == Ok({f(h(7,2),h(4,3))})'))
        for a,b,missing in [('x','a','a'),('z','y','z'),('b','a','b'),('c','c','c')]:
            expr = f'Binary({op}, Var("{a}"), Binary(Add, Var("{b}"), N(1)))'
            g[2].append((f'错误传播 · {a} {symbol} ({b} + 1)',f'assert eval({expr}, {env}) == Error(NameNotFound("{missing}"))'))
        for a,b in [(1,2),(5,0),(7,3),(-9,4),(2,-7),(0,1),(10,10)]:
            body = f'Binary({op}, Var("x"), Var("y"))'
            for params,x,y in [('["x","y"]',a,b),('["y","x"]',b,a)]:
                g[4].append((f'按位置绑定 · {params} · {a} {symbol} {b}',
                             f'assert apply(UserFn({params}, {body}), [{a},{b}]) == Ok({f(x,y)})'))
    def names(seq):
        return '['+','.join(f'"{s}"' for s in seq)+']'
    for params in ['', 'a','xy','yx','xyz','xyx','xxx','aba','abba','xyyzzy','zyxxyz','abcdaba','aaaabbbbcc','zzyyxx']:
        want = names(sorted({k for k in params if params.count(k)>1}))
        g[3].append((f'重复形参 · {names(params)}',f'assert distinct(find_duplicates({names(params)})) == {want}'))
    for params in ['', 'x','y','z','xy','yx','yz','xyz','xx','xxy','zyzy','aabbb']:
        ps = names(params)
        for body,used in [('N(7)',''),('Var("x")','x'),('Binary(Sub, Var("x"), Var("y"))','xy'),
                          ('Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z")))','xz')]:
            missing = names(sorted(set(used)-set(params)))
            dup = names(sorted({k for k in params if params.count(k)>1}))
            label = f'{ps} · {used or "常量"}'
            if dup=='[]':
                g[3].append(('未绑定变量 · '+label, f'assert distinct(find_unbound({body}, {ps})) == {missing}'))
            call = f'make_fn({ps}, {body})'
            if dup!='[]' or missing!='[]':
                tag,want = ('DuplicateParameterNames',dup) if dup!='[]' else ('VariablesNotBound',missing)
                expr = f'let assert Error({tag}(got)) = {call}\n        assert list.sort(got, string.compare) == {want}'
            else:
                expr = f'assert {call} == Ok(UserFn({ps}, {body}))'
            g[3].append(('构造与错误优先级 · '+label,expr))
    for params in ['', 'x','yx','xyz','abcd']:
        for n in range(6):
            args = list(range(1,n+1))
            want = 'Ok(42)' if n==len(params) else f'Error(WrongArgumentCount({len(params)}, {n}))'
            g[4].append((f'实参数量 · 期望 {len(params)} 实际 {n}',f'assert apply(UserFn({names(params)}, N(42)), {args}) == {want}'))
        g[4].append((f'直接构造的函数含自由变量 · {names(params)}',f'assert apply(UserFn({names(params)}, Var("t")), {[0]*len(params)}) == Error(NameNotFound("t"))'))
    emit('hw08','''import gleam/dict
import gleam/list
import gleam/string
import hw08.{Add, Sub, Mul, Div, N, Var, Binary, UserFn, NameNotFound, WrongArgumentCount,
  DuplicateParameterNames, VariablesNotBound, to_string, eval, find_duplicates,
  find_unbound, make_fn, apply}

fn distinct(xs: List(String)) {
  xs |> list.unique |> list.sort(string.compare)
}''',g)


if __name__=='__main__':
    programming()
    interpreters()
