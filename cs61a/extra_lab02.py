"""Test closures at boundaries, with asymmetric predicates and noncommuting functions."""
from mograde_cases import register

case = register(globals(), 'lab02')


def boundary(m, b, x):
    def unused(_):
        raise AssertionError('调用了不该执行的分支')
    left, right = (lambda n: n+7, unused) if x < b else (unused, lambda n: -2*n)
    assert m.piecewise(left, right, b)(x) == (x+7 if x < b else -2*x)


def count(m, n, rule):
    fn = m.count_cond(rule)
    for x in (n, n+1):
        assert fn(x) == sum(rule(x, i) for i in range(1, x+1))


def repeat(m, times, start):
    steps = [lambda x: x+3, lambda x: x*2, lambda x: 1-x]
    fn = m.cycle(*steps)(times)
    for x in (start, start+1):
        expected = x
        for i in range(times):
            expected = steps[i % 3](expected)
        assert fn(x) == expected


for b in (-10, -1, 0, 3, 11):
    for offset in (-7, -1, 0, 1, 12):
        case(4, f'分界点 {b} · 输入 {b+offset}', boundary, b, b+offset)
for name, rule in [('整除', lambda n,i: n%i == 0), ('尾项', lambda n,i: i == n),
                   ('无匹配', lambda n,i: i > n), ('奇偶', lambda n,i: (n+i)%2 == 1)]:
    for n in (1, 2, 3, 7, 10, 12, 21, 36):
        case(5, f'{name} · n={n}', count, n, rule)
for times in range(13):
    for x in (-7, 0, 5):
        case(8, f'轮换 {times} 次 · 起点 {x}', repeat, times, x)
