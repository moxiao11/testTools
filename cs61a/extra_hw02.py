"""HW02: Exercise closures, nonnumeric values and independently built Church numerals."""
import math
from operator import add, mul, xor
from functools import reduce

from mograde_cases import register

case = register(globals(), 'hw02')
terms = {
    '常量': lambda i: 3, '一次': lambda i: 2*i+1, '交替符号': lambda i: (-1)**i * i,
    '含零': lambda i: i-3, '平方偏移': lambda i: i*i-2, '分数': lambda i: i/4,
}


def product(hw, n, term):
    assert hw.product(n, term) == math.prod(map(term, range(1, n+1)))


for label, term in terms.items():
    for n in [1, 2, 3, 5, 8, 13, 20]:
        case(1, f'{label}序列 · n={n}', product, n, term)


def accumulate(hw, fuse, start, n, term):
    def limited(i):
        assert 1 <= i <= n
        return term(i)
    assert hw.accumulate(fuse, start, n, limited) == reduce(fuse, map(term, range(1, n+1)), start)


for label, fuse, start in [('加法', add, -13), ('乘法', mul, 2), ('最大值', max, -15),
                           ('最小值', min, 17), ('异或', xor, 7), ('带偏移的合并', lambda a,b: a+b-3, 4)]:
    for n in [0, 1, 2, 5, 9, 16]:
        case(2, f'累积 · {label} · n={n}', accumulate, fuse, start, n, terms['交替符号'])


def wrapper(hw, name, op, term, n):
    assert getattr(hw, name)(n, term) == op(map(term, range(1, n+1)))


for name, op, title in [('summation_using_accumulate', sum, '求和'), ('product_using_accumulate', math.prod, '求积')]:
    for label, term in terms.items():
        for n in [1, 4, 9]:
            case(2, f'{title} · {label} · n={n}', wrapper, name, op, term, n)


def repeater(hw, f, n, x, y):
    repeat = hw.make_repeater(f, n)
    for v in (x, y, x):
        expected = v
        for _ in range(n):
            expected = f(expected)
        assert repeat(v) == expected


for label, f, x, y in [('平移',lambda x:x-7,5,-6), ('取反',lambda x:-x,-9,3),
                       ('仿射',lambda x:3*x+2,0,2), ('字符串',lambda x:'('+x+')','x',''),
                       ('元组',lambda x:x+(7,),(),(1,2)), ('布尔',lambda x:not x,True,False)]:
    for n in [1, 2, 3, 4, 7, 12, 21]:
        case(3, f'多次复用 · {label} · n={n}', repeater, f, n, x, y)


def composite(hw, f, g, x, y):
    predicate = hw.composite_identity(f, g)
    for value in (x, y, x):
        assert predicate(value) is (f(g(value)) == g(f(value)))


ops = [('平移',lambda x:x+1), ('翻倍',lambda x:x*2), ('平方',lambda x:x*x),
       ('取反',lambda x:-x), ('常数',lambda x:0), ('绝对值',abs)]
for a, f in ops:
    for b, g in ops:
        case(4, f'{a}与{b} · 正负数及零', composite, f, g, -2, 0)
case(4, '非数值 · 首尾拼接', composite, lambda s:s+'!', lambda s:'>'+s, '', 'x')
case(4, '非数值 · 大小写', composite, str.upper, lambda s:s+'a', 'A', 'b')


def numeral(k):
    def apply(f):
        def repeat(x):
            for _ in range(k):
                x = f(x)
            return x
        return repeat
    return apply


def church(hw, k):
    assert hw.church_to_int(numeral(k)) == k
    if k in (1,2):
        assert (hw.one if k==1 else hw.two)(lambda x:x+'a')('s') == 's'+'a'*k


def arithmetic(hw, name, op, a, b):
    number = getattr(hw, name)(numeral(a), numeral(b))
    assert number(lambda x:x+'b')('z') == 'z'+'b'*op(a,b)


for n in range(10):
    case(5, f'转换与基本数 · {n}', church, n)
for name, op, label in [('add_church',add,'加法'),('mul_church',mul,'乘法'),('pow_church',pow,'乘方')]:
    for a in range(5):
        for b in range(4):
            if name=='pow_church' and a==b==0:
                continue
            case(5, f'丘奇{label} · ({a}, {b})', arithmetic, name, op, a, b)
