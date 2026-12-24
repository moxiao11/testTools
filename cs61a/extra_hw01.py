"""MoGrade 独立加测。只使用作业公开接口，不修改原题测试。"""
from contextlib import redirect_stdout
from io import StringIO

import hw01


def test_zero():
    assert hw01.a_plus_abs_b(-6, 0) == -6


def test_negative_sum():
    assert hw01.a_plus_abs_b(-9, -2) == -7


def test_repeated_min():
    assert hw01.two_of_three(2, 9, 2) == 8


def test_repeated_max():
    assert hw01.two_of_three(4, 4, 1) == 17


def test_smallest_prime():
    assert hw01.largest_factor(2) == 1


def test_square():
    assert hw01.largest_factor(49) == 7


def test_even_start():
    output = StringIO()
    with redirect_stdout(output):
        length = hw01.hailstone(4)
    assert (output.getvalue(), length) == ("4\n2\n1\n", 3)


def test_odd_start():
    output = StringIO()
    with redirect_stdout(output):
        length = hw01.hailstone(3)
    assert (output.getvalue(), length) == ("3\n10\n5\n16\n8\n4\n2\n1\n", 8)
