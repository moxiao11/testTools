"""Independent, local short-answer practice aligned with the ten CS 61C topics."""

import math
import re
import struct
from fractions import Fraction


def expected(number):
    if number == "hw01":
        return [
            (-38) & 255,
            int.from_bytes(b"\x9a", "big", signed=True) & 65535,
            (217 + 91) % 256,
            (~0x35 + 1) & 255,
            -(1 << 11),
        ]
    if number == "hw02":
        values = [7, 2, 9, 4]
        return [
            0x1000 + 7 * 4,
            values[2] + values[0],
            len(b"RV\0core".split(b"\0")[0]),
            len(b"cache\0"),
            4 * math.ceil((4 + 4 + 2) / 4),
        ]
    if number == "hw03":
        bits = int.from_bytes(struct.pack(">f", -6.5), "big")
        return [7 * 9 * 4, (4 * 9 + 2) * 4, bits >> 31, (bits >> 23) & 255, bits & ((1 << 23) - 1)]
    if number == "hw04":
        return [17 - 24, 4 * 6, 0x80000010 >> 3, (0x80000010 - (1 << 32)) >> 3, 0x240 + 4]
    if number == "hw05":
        return [37 * 4, (0x12C - 0x100) // 2, (1 ^ 0) & (1 | 0), 50 + 300 + 50, 10**6 // 400]
    if number == "hw06":
        return [(0x00B50633 >> 7) & 31, 14 - 9, 0, 0x4000 + 20, sum([170, 90, 120, 190, 60])]
    if number == "hw07":
        return [20 + 5 - 1, 0, 1, 2, Fraction(40 + 4 + 6 + 2 * 2, 40)]
    if number == "hw08":
        offset = int(math.log2(64))
        index = int(math.log2(32768 / (64 * 4)))
        cache = [None] * 4
        misses = 0
        for block in [0, 4, 0, 1, 1, 4]:
            line = block % 4
            misses += cache[line] != block
            cache[line] = block
        return [offset, index, 32 - index - offset, misses, 2 + Fraction(4, 100) * 50]
    if number == "hw09":
        serial = Fraction(1, 5)
        return [256 // 32, 103 % 8, 1 / (serial + (1 - serial) / 4), 1 / serial, int(math.log2(32))]
    if number == "hw10":
        return [12, 0x12345ABC >> 12, (0x37 << 12) | 0xABC, (1 << 20) * 4, 32 * 4]
    raise ValueError("无效的自测编号。")


def parse(text):
    if text in {"?", ""}:
        return None
    if len(text) > 48:
        raise ValueError("数字过长。")
    if re.fullmatch(r"[-+]?0(?:[bB][01]+|[xX][a-fA-F0-9]+)", text):
        return int(text, 0)
    if re.fullmatch(r"[-+]?\d+(?:\.\d+|/[1-9]\d*)?", text):
        return Fraction(text)
    raise ValueError("请填写整数、小数、分数，或用 0b、0x 标注进制。")


def evaluate(r):
    lines = (r.root / "answers.txt").read_text(encoding="utf-8-sig").splitlines()
    values = expected(r.folder)
    if len(lines) != len(values):
        raise ValueError("answers.txt 应有五行，每行一题，未答保留 ?。")
    flags = []
    for i, (s, value) in enumerate(zip(lines, values), 1):
        try:
            flags.append(parse(s.strip()) == value)
        except ValueError as e:
            raise ValueError(f"第 {i} 行格式有误。{e}") from None
    return {"q1": flags}
