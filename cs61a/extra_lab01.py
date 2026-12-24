"""Exercise positions, ordering, products and printed multiples."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations
from math import prod
from mograde_cases import register

case = register(globals(), 'lab01')


def digit(m, n, k):
    assert m.pick_digit(n, k) == int(str(n).zfill(k + 1)[-1 - k])


def middle(m, values):
    assert m.middle(*values) == sorted(values)[1]


def factorial(m, n, k):
    assert m.falling(n, k) == prod(range(n-k+1, n+1))


def multiples(m, n, k):
    log = StringIO()
    with redirect_stdout(log):
        count = m.divisible_by_k(n, k)
    assert count == n // k
    assert log.getvalue().splitlines() == [str(i) for i in range(k, n+1, k)]


def eights(m, n):
    assert m.double_eights(n) == ('88' in str(n))


def total(m, n):
    assert m.sum_digits(n) == sum(map(int, str(n)))


numbers = [1, 2, 8, 10, 80, 88, 98, 108, 188, 808, 880, 888, 8008, 1234, 8088,
           8878, 8899, 90000, 89898, 888881, 123456789, 88000000008, 10**18 + 88]
for n in numbers:
    for k in sorted({0, 1, len(str(n))-1, len(str(n)), len(str(n))+3}):
        case(3, f'{n} · 右起第 {k} 位', digit, n, k)
    case(7, f'相邻检查 · {n}', eights, n)
    case(9, f'数位求和 · {n}', total, n)
for values in [(-3, 0, 8), (10, 11, 12), (-20, -9, -1), (1, 9, 10**16)]:
    for v in permutations(values):
        case(4, f'排列 · {v}', middle, v)
for n in (1, 2, 3, 5, 7, 10, 12, 16):
    for k in range(n+1):
        case(5, f'下降阶乘 · n={n}, k={k}', factorial, n, k)
    for k in (1, 2, 3, 5, 8, 17):
        case(6, f'逐行核对及计数 · n={n}, k={k}', multiples, n, k)
