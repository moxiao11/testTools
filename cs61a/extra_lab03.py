"""Cover list traversal, digit multiplicity and bounded reachability."""
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
from math import isqrt
from mograde_cases import register

case = register(globals(), 'lab03')


def printed(m, seq, r):
    log = StringIO()
    with redirect_stdout(log):
        m.print_if(seq[:], lambda x: x%3 == r)
    assert log.getvalue().splitlines() == [str(x) for x in seq if x%3 == r]


def nearby(m, seq, k):
    assert m.close(seq[:], k) == sum(i-k <= x <= i+k for i,x in enumerate(seq))


def roots(m, seq):
    assert m.squares(seq[:]) == [isqrt(x) for x in seq if isqrt(x)**2 == x]


def adjacent(m, n):
    assert m.double_eights(n) == ('88' in str(n))


def flat(m, seq, expected):
    original = deepcopy(seq)
    assert m.flatten(seq) == expected
    assert seq == original


def pairs(m, n):
    digits = list(map(int, str(n)))
    assert m.ten_pairs(n) == sum(a+b == 10 for a,b in combinations(digits, 2))


def reachable(m, start, end, limit):
    seen = {start}
    for _ in range(limit):
        seen |= {v for x in seen for v in (x-2, 3*x)}
    assert m.make_onion(lambda x:x-2, lambda x:3*x)(start, end, limit) == (end in seen)


for n in range(13):
    seq = [(i*5+n)%12 for i in range(n)]
    for k in range(3):
        case(2, f'逐行筛选 · 长度 {n} · 余数 {k}', printed, seq, k)
        case(3, f'距离边界 · 长度 {n} · k={k}', nearby, seq, k)
    for v in [[x+1 for x in seq], [x*x+1 for x in seq] + [1, 4, 4]]:
        case(5, f'平方根 · 输入 {v}', roots, v)
    for j,v in enumerate([[seq[:2],[],[seq[2:]]], [[[[seq]]]]]):
        case(7, f'嵌套 {j+1} · 长度 {n}', flat, v, seq)
for n in (1, 8, 18, 19, 28, 55, 88, 188, 555, 808, 888, 889, 8188, 1919, 8870,
          8888, 9901, 12345, 65446, 808088, 111999, 555555, 123456789):
    case(6, f'递归查找 · {n}', adjacent, n)
    case(8, f'重复数字配对 · {n}', pairs, n)
for k in range(6):
    for y in (-7, -1, 1, 3, 5, 7, 9, 15, 27, 45):
        case(9, f'从 3 到 {y} · 至多 {k} 步', reachable, 3, y, k)
