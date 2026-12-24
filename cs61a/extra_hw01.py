"""HW01: Check printed output and return values independently."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import product

from mograde_cases import register

case = register(globals(), 'hw01')


def absolute(hw, a, b):
    assert hw.a_plus_abs_b(a, b) == a + abs(b)


for a, b in product([-9, -6, -1, 0, 1, 12, 10**18], [-11, -2, 0, 2, 11, -10**18]):
    case(1, f'符号与零 · ({a}, {b})', absolute, a, b)
for a, b in [(1.5, -0.25), (-2.75, 1.5), (0.0, -0.125)]:
    case(1, f'小数 · ({a}, {b})', absolute, a, b)


def smallest(hw, values):
    a, b, _ = sorted(values)
    assert hw.two_of_three(*values) == a*a + b*b


for triple in product([1, 2, 4, 9], repeat=3):
    case(2, f'次序与重复值 · {triple}', smallest, triple)
for triple in [(0.5, 1.25, 3), (2**32, 2**32+1, 2**32-1)]:
    case(2, f'数值范围 · {triple}', smallest, triple)


def factor(hw, n):
    # Enumerate proper factors on small inputs to derive the expected maximum.
    assert hw.largest_factor(n) == max(k for k in range(1, n) if n % k == 0)


for n in [*range(2, 33), 35, 49, 64, 81, 97, 121, 143, 169, 221, 289, 361, 625, 997, 1024, 1025, 2025, 4093]:
    case(3, f'最大真因数 · n={n}', factor, n)


def sequence(hw, n):
    output = StringIO()
    with redirect_stdout(output):
        length = hw.hailstone(n)
    lines = output.getvalue().splitlines()
    assert lines and lines[0] == str(n) and lines[-1] == '1'
    assert output.getvalue().endswith('\n')
    assert len(lines) == length
    for a, b in zip(lines, lines[1:]):
        v = int(a)
        assert v != 1 and b == str(3*v+1 if v % 2 else v//2)


for n in [*range(1, 33), 41, 54, 73, 97, 127, 128, 129, 231, 6171, 2**20]:
    case(4, f'逐行输出与长度 · n={n}', sequence, n)
