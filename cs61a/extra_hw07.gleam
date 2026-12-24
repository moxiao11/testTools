//// MoGrade · 本地加测。由 generate_gleam.py 生成。
import grader.{question, check}
import gleam/int
import hw07.{pow, smallest_factor, min, sqrt, pairs, longest_increasing}

pub fn main() {
  grader.main([
    question("q1", 0, [
      // 乘方 · 底数 -3 · 指数 0
      check("q1_001", fn() { assert pow(-3, 0) == 1 }),
      // 乘方 · 底数 -3 · 指数 1
      check("q1_002", fn() { assert pow(-3, 1) == -3 }),
      // 乘方 · 底数 -3 · 指数 2
      check("q1_003", fn() { assert pow(-3, 2) == 9 }),
      // 乘方 · 底数 -3 · 指数 3
      check("q1_004", fn() { assert pow(-3, 3) == -27 }),
      // 乘方 · 底数 -3 · 指数 4
      check("q1_005", fn() { assert pow(-3, 4) == 81 }),
      // 乘方 · 底数 -3 · 指数 7
      check("q1_006", fn() { assert pow(-3, 7) == -2187 }),
      // 乘方 · 底数 -3 · 指数 8
      check("q1_007", fn() { assert pow(-3, 8) == 6561 }),
      // 乘方 · 底数 -3 · 指数 11
      check("q1_008", fn() { assert pow(-3, 11) == -177147 }),
      // 乘方 · 底数 -3 · 指数 16
      check("q1_009", fn() { assert pow(-3, 16) == 43046721 }),
      // 乘方 · 底数 -3 · 指数 21
      check("q1_010", fn() { assert pow(-3, 21) == -10460353203 }),
      // 乘方 · 底数 -2 · 指数 0
      check("q1_011", fn() { assert pow(-2, 0) == 1 }),
      // 乘方 · 底数 -2 · 指数 1
      check("q1_012", fn() { assert pow(-2, 1) == -2 }),
      // 乘方 · 底数 -2 · 指数 2
      check("q1_013", fn() { assert pow(-2, 2) == 4 }),
      // 乘方 · 底数 -2 · 指数 3
      check("q1_014", fn() { assert pow(-2, 3) == -8 }),
      // 乘方 · 底数 -2 · 指数 4
      check("q1_015", fn() { assert pow(-2, 4) == 16 }),
      // 乘方 · 底数 -2 · 指数 7
      check("q1_016", fn() { assert pow(-2, 7) == -128 }),
      // 乘方 · 底数 -2 · 指数 8
      check("q1_017", fn() { assert pow(-2, 8) == 256 }),
      // 乘方 · 底数 -2 · 指数 11
      check("q1_018", fn() { assert pow(-2, 11) == -2048 }),
      // 乘方 · 底数 -2 · 指数 16
      check("q1_019", fn() { assert pow(-2, 16) == 65536 }),
      // 乘方 · 底数 -2 · 指数 21
      check("q1_020", fn() { assert pow(-2, 21) == -2097152 }),
      // 乘方 · 底数 -1 · 指数 0
      check("q1_021", fn() { assert pow(-1, 0) == 1 }),
      // 乘方 · 底数 -1 · 指数 1
      check("q1_022", fn() { assert pow(-1, 1) == -1 }),
      // 乘方 · 底数 -1 · 指数 2
      check("q1_023", fn() { assert pow(-1, 2) == 1 }),
      // 乘方 · 底数 -1 · 指数 3
      check("q1_024", fn() { assert pow(-1, 3) == -1 }),
      // 乘方 · 底数 -1 · 指数 4
      check("q1_025", fn() { assert pow(-1, 4) == 1 }),
      // 乘方 · 底数 -1 · 指数 7
      check("q1_026", fn() { assert pow(-1, 7) == -1 }),
      // 乘方 · 底数 -1 · 指数 8
      check("q1_027", fn() { assert pow(-1, 8) == 1 }),
      // 乘方 · 底数 -1 · 指数 11
      check("q1_028", fn() { assert pow(-1, 11) == -1 }),
      // 乘方 · 底数 -1 · 指数 16
      check("q1_029", fn() { assert pow(-1, 16) == 1 }),
      // 乘方 · 底数 -1 · 指数 21
      check("q1_030", fn() { assert pow(-1, 21) == -1 }),
      // 乘方 · 底数 0 · 指数 1
      check("q1_031", fn() { assert pow(0, 1) == 0 }),
      // 乘方 · 底数 0 · 指数 2
      check("q1_032", fn() { assert pow(0, 2) == 0 }),
      // 乘方 · 底数 0 · 指数 3
      check("q1_033", fn() { assert pow(0, 3) == 0 }),
      // 乘方 · 底数 0 · 指数 4
      check("q1_034", fn() { assert pow(0, 4) == 0 }),
      // 乘方 · 底数 0 · 指数 7
      check("q1_035", fn() { assert pow(0, 7) == 0 }),
      // 乘方 · 底数 0 · 指数 8
      check("q1_036", fn() { assert pow(0, 8) == 0 }),
      // 乘方 · 底数 0 · 指数 11
      check("q1_037", fn() { assert pow(0, 11) == 0 }),
      // 乘方 · 底数 0 · 指数 16
      check("q1_038", fn() { assert pow(0, 16) == 0 }),
      // 乘方 · 底数 0 · 指数 21
      check("q1_039", fn() { assert pow(0, 21) == 0 }),
      // 乘方 · 底数 1 · 指数 0
      check("q1_040", fn() { assert pow(1, 0) == 1 }),
      // 乘方 · 底数 1 · 指数 1
      check("q1_041", fn() { assert pow(1, 1) == 1 }),
      // 乘方 · 底数 1 · 指数 2
      check("q1_042", fn() { assert pow(1, 2) == 1 }),
      // 乘方 · 底数 1 · 指数 3
      check("q1_043", fn() { assert pow(1, 3) == 1 }),
      // 乘方 · 底数 1 · 指数 4
      check("q1_044", fn() { assert pow(1, 4) == 1 }),
      // 乘方 · 底数 1 · 指数 7
      check("q1_045", fn() { assert pow(1, 7) == 1 }),
      // 乘方 · 底数 1 · 指数 8
      check("q1_046", fn() { assert pow(1, 8) == 1 }),
      // 乘方 · 底数 1 · 指数 11
      check("q1_047", fn() { assert pow(1, 11) == 1 }),
      // 乘方 · 底数 1 · 指数 16
      check("q1_048", fn() { assert pow(1, 16) == 1 }),
      // 乘方 · 底数 1 · 指数 21
      check("q1_049", fn() { assert pow(1, 21) == 1 }),
      // 乘方 · 底数 2 · 指数 0
      check("q1_050", fn() { assert pow(2, 0) == 1 }),
      // 乘方 · 底数 2 · 指数 1
      check("q1_051", fn() { assert pow(2, 1) == 2 }),
      // 乘方 · 底数 2 · 指数 2
      check("q1_052", fn() { assert pow(2, 2) == 4 }),
      // 乘方 · 底数 2 · 指数 3
      check("q1_053", fn() { assert pow(2, 3) == 8 }),
      // 乘方 · 底数 2 · 指数 4
      check("q1_054", fn() { assert pow(2, 4) == 16 }),
      // 乘方 · 底数 2 · 指数 7
      check("q1_055", fn() { assert pow(2, 7) == 128 }),
      // 乘方 · 底数 2 · 指数 8
      check("q1_056", fn() { assert pow(2, 8) == 256 }),
      // 乘方 · 底数 2 · 指数 11
      check("q1_057", fn() { assert pow(2, 11) == 2048 }),
      // 乘方 · 底数 2 · 指数 16
      check("q1_058", fn() { assert pow(2, 16) == 65536 }),
      // 乘方 · 底数 2 · 指数 21
      check("q1_059", fn() { assert pow(2, 21) == 2097152 }),
      // 乘方 · 底数 3 · 指数 0
      check("q1_060", fn() { assert pow(3, 0) == 1 }),
      // 乘方 · 底数 3 · 指数 1
      check("q1_061", fn() { assert pow(3, 1) == 3 }),
      // 乘方 · 底数 3 · 指数 2
      check("q1_062", fn() { assert pow(3, 2) == 9 }),
      // 乘方 · 底数 3 · 指数 3
      check("q1_063", fn() { assert pow(3, 3) == 27 }),
      // 乘方 · 底数 3 · 指数 4
      check("q1_064", fn() { assert pow(3, 4) == 81 }),
      // 乘方 · 底数 3 · 指数 7
      check("q1_065", fn() { assert pow(3, 7) == 2187 }),
      // 乘方 · 底数 3 · 指数 8
      check("q1_066", fn() { assert pow(3, 8) == 6561 }),
      // 乘方 · 底数 3 · 指数 11
      check("q1_067", fn() { assert pow(3, 11) == 177147 }),
      // 乘方 · 底数 3 · 指数 16
      check("q1_068", fn() { assert pow(3, 16) == 43046721 }),
      // 乘方 · 底数 3 · 指数 21
      check("q1_069", fn() { assert pow(3, 21) == 10460353203 }),
      // 乘方 · 底数 5 · 指数 0
      check("q1_070", fn() { assert pow(5, 0) == 1 }),
      // 乘方 · 底数 5 · 指数 1
      check("q1_071", fn() { assert pow(5, 1) == 5 }),
      // 乘方 · 底数 5 · 指数 2
      check("q1_072", fn() { assert pow(5, 2) == 25 }),
      // 乘方 · 底数 5 · 指数 3
      check("q1_073", fn() { assert pow(5, 3) == 125 }),
      // 乘方 · 底数 5 · 指数 4
      check("q1_074", fn() { assert pow(5, 4) == 625 }),
      // 乘方 · 底数 5 · 指数 7
      check("q1_075", fn() { assert pow(5, 7) == 78125 }),
      // 乘方 · 底数 5 · 指数 8
      check("q1_076", fn() { assert pow(5, 8) == 390625 }),
      // 乘方 · 底数 5 · 指数 11
      check("q1_077", fn() { assert pow(5, 11) == 48828125 }),
      // 乘方 · 底数 5 · 指数 16
      check("q1_078", fn() { assert pow(5, 16) == 152587890625 }),
      // 乘方 · 底数 5 · 指数 21
      check("q1_079", fn() { assert pow(5, 21) == 476837158203125 }),
      // 大指数 · 底数 0 · 指数 1000000
      check("q1_080", fn() { assert pow(0, 1000000) == 0 }),
      // 大指数 · 底数 -1 · 指数 10000001
      check("q1_081", fn() { assert pow(-1, 10000001) == -1 }),
      // 大指数 · 底数 -1 · 指数 10000000
      check("q1_082", fn() { assert pow(-1, 10000000) == 1 }),
      // 大指数 · 底数 2 · 指数 50
      check("q1_083", fn() { assert pow(2, 50) == 1125899906842624 }),
    ]),
    question("q2", 0, [
      // 最小因数 · 2
      check("q2_001", fn() { assert smallest_factor(2) == 2 }),
      // 最小因数 · 3
      check("q2_002", fn() { assert smallest_factor(3) == 3 }),
      // 最小因数 · 4
      check("q2_003", fn() { assert smallest_factor(4) == 2 }),
      // 最小因数 · 5
      check("q2_004", fn() { assert smallest_factor(5) == 5 }),
      // 最小因数 · 6
      check("q2_005", fn() { assert smallest_factor(6) == 2 }),
      // 最小因数 · 7
      check("q2_006", fn() { assert smallest_factor(7) == 7 }),
      // 最小因数 · 8
      check("q2_007", fn() { assert smallest_factor(8) == 2 }),
      // 最小因数 · 9
      check("q2_008", fn() { assert smallest_factor(9) == 3 }),
      // 最小因数 · 10
      check("q2_009", fn() { assert smallest_factor(10) == 2 }),
      // 最小因数 · 11
      check("q2_010", fn() { assert smallest_factor(11) == 11 }),
      // 最小因数 · 12
      check("q2_011", fn() { assert smallest_factor(12) == 2 }),
      // 最小因数 · 13
      check("q2_012", fn() { assert smallest_factor(13) == 13 }),
      // 最小因数 · 14
      check("q2_013", fn() { assert smallest_factor(14) == 2 }),
      // 最小因数 · 15
      check("q2_014", fn() { assert smallest_factor(15) == 3 }),
      // 最小因数 · 16
      check("q2_015", fn() { assert smallest_factor(16) == 2 }),
      // 最小因数 · 17
      check("q2_016", fn() { assert smallest_factor(17) == 17 }),
      // 最小因数 · 18
      check("q2_017", fn() { assert smallest_factor(18) == 2 }),
      // 最小因数 · 19
      check("q2_018", fn() { assert smallest_factor(19) == 19 }),
      // 最小因数 · 20
      check("q2_019", fn() { assert smallest_factor(20) == 2 }),
      // 最小因数 · 21
      check("q2_020", fn() { assert smallest_factor(21) == 3 }),
      // 最小因数 · 22
      check("q2_021", fn() { assert smallest_factor(22) == 2 }),
      // 最小因数 · 23
      check("q2_022", fn() { assert smallest_factor(23) == 23 }),
      // 最小因数 · 24
      check("q2_023", fn() { assert smallest_factor(24) == 2 }),
      // 最小因数 · 25
      check("q2_024", fn() { assert smallest_factor(25) == 5 }),
      // 最小因数 · 26
      check("q2_025", fn() { assert smallest_factor(26) == 2 }),
      // 最小因数 · 27
      check("q2_026", fn() { assert smallest_factor(27) == 3 }),
      // 最小因数 · 28
      check("q2_027", fn() { assert smallest_factor(28) == 2 }),
      // 最小因数 · 29
      check("q2_028", fn() { assert smallest_factor(29) == 29 }),
      // 最小因数 · 30
      check("q2_029", fn() { assert smallest_factor(30) == 2 }),
      // 最小因数 · 31
      check("q2_030", fn() { assert smallest_factor(31) == 31 }),
      // 最小因数 · 32
      check("q2_031", fn() { assert smallest_factor(32) == 2 }),
      // 最小因数 · 33
      check("q2_032", fn() { assert smallest_factor(33) == 3 }),
      // 最小因数 · 34
      check("q2_033", fn() { assert smallest_factor(34) == 2 }),
      // 最小因数 · 35
      check("q2_034", fn() { assert smallest_factor(35) == 5 }),
      // 最小因数 · 36
      check("q2_035", fn() { assert smallest_factor(36) == 2 }),
      // 最小因数 · 37
      check("q2_036", fn() { assert smallest_factor(37) == 37 }),
      // 最小因数 · 38
      check("q2_037", fn() { assert smallest_factor(38) == 2 }),
      // 最小因数 · 39
      check("q2_038", fn() { assert smallest_factor(39) == 3 }),
      // 最小因数 · 40
      check("q2_039", fn() { assert smallest_factor(40) == 2 }),
      // 最小因数 · 41
      check("q2_040", fn() { assert smallest_factor(41) == 41 }),
      // 最小因数 · 49
      check("q2_041", fn() { assert smallest_factor(49) == 7 }),
      // 最小因数 · 77
      check("q2_042", fn() { assert smallest_factor(77) == 7 }),
      // 最小因数 · 81
      check("q2_043", fn() { assert smallest_factor(81) == 3 }),
      // 最小因数 · 91
      check("q2_044", fn() { assert smallest_factor(91) == 7 }),
      // 最小因数 · 97
      check("q2_045", fn() { assert smallest_factor(97) == 97 }),
      // 最小因数 · 121
      check("q2_046", fn() { assert smallest_factor(121) == 11 }),
      // 最小因数 · 143
      check("q2_047", fn() { assert smallest_factor(143) == 11 }),
      // 最小因数 · 169
      check("q2_048", fn() { assert smallest_factor(169) == 13 }),
      // 最小因数 · 289
      check("q2_049", fn() { assert smallest_factor(289) == 17 }),
      // 最小因数 · 361
      check("q2_050", fn() { assert smallest_factor(361) == 19 }),
      // 最小因数 · 437
      check("q2_051", fn() { assert smallest_factor(437) == 19 }),
      // 最小因数 · 529
      check("q2_052", fn() { assert smallest_factor(529) == 23 }),
      // 最小因数 · 841
      check("q2_053", fn() { assert smallest_factor(841) == 29 }),
      // 最小因数 · 899
      check("q2_054", fn() { assert smallest_factor(899) == 29 }),
      // 最小因数 · 997
      check("q2_055", fn() { assert smallest_factor(997) == 997 }),
      // 最小因数 · 1024
      check("q2_056", fn() { assert smallest_factor(1024) == 2 }),
      // 最小因数 · 2025
      check("q2_057", fn() { assert smallest_factor(2025) == 3 }),
    ]),
    question("q3", 0, [
      // 区间 [-11,-10) · 递增
      check("q3_001", fn() { assert min(-11, -10, fn(x) { x }) == -11 }),
      // 区间 [-11,-10) · 递减
      check("q3_002", fn() { assert min(-11, -10, fn(x) { 0 - x }) == -11 }),
      // 区间 [-11,-10) · 平方
      check("q3_003", fn() { assert min(-11, -10, fn(x) { x * x }) == -11 }),
      // 区间 [-11,-10) · 绝对值
      check("q3_004", fn() { assert min(-11, -10, fn(x) { int.absolute_value(x) }) == -11 }),
      // 区间 [-11,-10) · 并列
      check("q3_005", fn() { assert min(-11, -10, fn(x) { int.absolute_value(x) % 3 }) == -11 }),
      // 区间 [-11,-10) · 常量
      check("q3_006", fn() { assert min(-11, -10, fn(_) { 0 }) == -11 }),
      // 区间 [-10,-2) · 递增
      check("q3_007", fn() { assert min(-10, -2, fn(x) { x }) == -10 }),
      // 区间 [-10,-2) · 递减
      check("q3_008", fn() { assert min(-10, -2, fn(x) { 0 - x }) == -3 }),
      // 区间 [-10,-2) · 平方
      check("q3_009", fn() { assert min(-10, -2, fn(x) { x * x }) == -3 }),
      // 区间 [-10,-2) · 绝对值
      check("q3_010", fn() { assert min(-10, -2, fn(x) { int.absolute_value(x) }) == -3 }),
      // 区间 [-10,-2) · 并列
      check("q3_011", fn() { assert min(-10, -2, fn(x) { int.absolute_value(x) % 3 }) == -9 }),
      // 区间 [-10,-2) · 常量
      check("q3_012", fn() { assert min(-10, -2, fn(_) { 0 }) == -10 }),
      // 区间 [-5,0) · 递增
      check("q3_013", fn() { assert min(-5, 0, fn(x) { x }) == -5 }),
      // 区间 [-5,0) · 递减
      check("q3_014", fn() { assert min(-5, 0, fn(x) { 0 - x }) == -1 }),
      // 区间 [-5,0) · 平方
      check("q3_015", fn() { assert min(-5, 0, fn(x) { x * x }) == -1 }),
      // 区间 [-5,0) · 绝对值
      check("q3_016", fn() { assert min(-5, 0, fn(x) { int.absolute_value(x) }) == -1 }),
      // 区间 [-5,0) · 并列
      check("q3_017", fn() { assert min(-5, 0, fn(x) { int.absolute_value(x) % 3 }) == -3 }),
      // 区间 [-5,0) · 常量
      check("q3_018", fn() { assert min(-5, 0, fn(_) { 0 }) == -5 }),
      // 区间 [-4,6) · 递增
      check("q3_019", fn() { assert min(-4, 6, fn(x) { x }) == -4 }),
      // 区间 [-4,6) · 递减
      check("q3_020", fn() { assert min(-4, 6, fn(x) { 0 - x }) == 5 }),
      // 区间 [-4,6) · 平方
      check("q3_021", fn() { assert min(-4, 6, fn(x) { x * x }) == 0 }),
      // 区间 [-4,6) · 绝对值
      check("q3_022", fn() { assert min(-4, 6, fn(x) { int.absolute_value(x) }) == 0 }),
      // 区间 [-4,6) · 并列
      check("q3_023", fn() { assert min(-4, 6, fn(x) { int.absolute_value(x) % 3 }) == -3 }),
      // 区间 [-4,6) · 常量
      check("q3_024", fn() { assert min(-4, 6, fn(_) { 0 }) == -4 }),
      // 区间 [2,4) · 递增
      check("q3_025", fn() { assert min(2, 4, fn(x) { x }) == 2 }),
      // 区间 [2,4) · 递减
      check("q3_026", fn() { assert min(2, 4, fn(x) { 0 - x }) == 3 }),
      // 区间 [2,4) · 平方
      check("q3_027", fn() { assert min(2, 4, fn(x) { x * x }) == 2 }),
      // 区间 [2,4) · 绝对值
      check("q3_028", fn() { assert min(2, 4, fn(x) { int.absolute_value(x) }) == 2 }),
      // 区间 [2,4) · 并列
      check("q3_029", fn() { assert min(2, 4, fn(x) { int.absolute_value(x) % 3 }) == 3 }),
      // 区间 [2,4) · 常量
      check("q3_030", fn() { assert min(2, 4, fn(_) { 0 }) == 2 }),
      // 区间 [3,12) · 递增
      check("q3_031", fn() { assert min(3, 12, fn(x) { x }) == 3 }),
      // 区间 [3,12) · 递减
      check("q3_032", fn() { assert min(3, 12, fn(x) { 0 - x }) == 11 }),
      // 区间 [3,12) · 平方
      check("q3_033", fn() { assert min(3, 12, fn(x) { x * x }) == 3 }),
      // 区间 [3,12) · 绝对值
      check("q3_034", fn() { assert min(3, 12, fn(x) { int.absolute_value(x) }) == 3 }),
      // 区间 [3,12) · 并列
      check("q3_035", fn() { assert min(3, 12, fn(x) { int.absolute_value(x) % 3 }) == 3 }),
      // 区间 [3,12) · 常量
      check("q3_036", fn() { assert min(3, 12, fn(_) { 0 }) == 3 }),
      // 区间 [10,31) · 递增
      check("q3_037", fn() { assert min(10, 31, fn(x) { x }) == 10 }),
      // 区间 [10,31) · 递减
      check("q3_038", fn() { assert min(10, 31, fn(x) { 0 - x }) == 30 }),
      // 区间 [10,31) · 平方
      check("q3_039", fn() { assert min(10, 31, fn(x) { x * x }) == 10 }),
      // 区间 [10,31) · 绝对值
      check("q3_040", fn() { assert min(10, 31, fn(x) { int.absolute_value(x) }) == 10 }),
      // 区间 [10,31) · 并列
      check("q3_041", fn() { assert min(10, 31, fn(x) { int.absolute_value(x) % 3 }) == 12 }),
      // 区间 [10,31) · 常量
      check("q3_042", fn() { assert min(10, 31, fn(_) { 0 }) == 10 }),
      // 区间 [1,2) · 递增
      check("q3_043", fn() { assert min(1, 2, fn(x) { x }) == 1 }),
      // 区间 [1,2) · 递减
      check("q3_044", fn() { assert min(1, 2, fn(x) { 0 - x }) == 1 }),
      // 区间 [1,2) · 平方
      check("q3_045", fn() { assert min(1, 2, fn(x) { x * x }) == 1 }),
      // 区间 [1,2) · 绝对值
      check("q3_046", fn() { assert min(1, 2, fn(x) { int.absolute_value(x) }) == 1 }),
      // 区间 [1,2) · 并列
      check("q3_047", fn() { assert min(1, 2, fn(x) { int.absolute_value(x) % 3 }) == 1 }),
      // 区间 [1,2) · 常量
      check("q3_048", fn() { assert min(1, 2, fn(_) { 0 }) == 1 }),
      // 最接近平方 · 1
      check("q3_049", fn() { assert sqrt(1) == 1 }),
      // 最接近平方 · 2
      check("q3_050", fn() { assert sqrt(2) == 1 }),
      // 最接近平方 · 3
      check("q3_051", fn() { assert sqrt(3) == 2 }),
      // 最接近平方 · 4
      check("q3_052", fn() { assert sqrt(4) == 2 }),
      // 最接近平方 · 5
      check("q3_053", fn() { assert sqrt(5) == 2 }),
      // 最接近平方 · 6
      check("q3_054", fn() { assert sqrt(6) == 2 }),
      // 最接近平方 · 7
      check("q3_055", fn() { assert sqrt(7) == 3 }),
      // 最接近平方 · 8
      check("q3_056", fn() { assert sqrt(8) == 3 }),
      // 最接近平方 · 9
      check("q3_057", fn() { assert sqrt(9) == 3 }),
      // 最接近平方 · 10
      check("q3_058", fn() { assert sqrt(10) == 3 }),
      // 最接近平方 · 12
      check("q3_059", fn() { assert sqrt(12) == 3 }),
      // 最接近平方 · 13
      check("q3_060", fn() { assert sqrt(13) == 4 }),
      // 最接近平方 · 15
      check("q3_061", fn() { assert sqrt(15) == 4 }),
      // 最接近平方 · 16
      check("q3_062", fn() { assert sqrt(16) == 4 }),
      // 最接近平方 · 17
      check("q3_063", fn() { assert sqrt(17) == 4 }),
      // 最接近平方 · 20
      check("q3_064", fn() { assert sqrt(20) == 4 }),
      // 最接近平方 · 21
      check("q3_065", fn() { assert sqrt(21) == 5 }),
      // 最接近平方 · 24
      check("q3_066", fn() { assert sqrt(24) == 5 }),
      // 最接近平方 · 25
      check("q3_067", fn() { assert sqrt(25) == 5 }),
      // 最接近平方 · 26
      check("q3_068", fn() { assert sqrt(26) == 5 }),
      // 最接近平方 · 30
      check("q3_069", fn() { assert sqrt(30) == 5 }),
      // 最接近平方 · 31
      check("q3_070", fn() { assert sqrt(31) == 6 }),
      // 最接近平方 · 63
      check("q3_071", fn() { assert sqrt(63) == 8 }),
      // 最接近平方 · 64
      check("q3_072", fn() { assert sqrt(64) == 8 }),
      // 最接近平方 · 65
      check("q3_073", fn() { assert sqrt(65) == 8 }),
      // 最接近平方 · 72
      check("q3_074", fn() { assert sqrt(72) == 8 }),
      // 最接近平方 · 73
      check("q3_075", fn() { assert sqrt(73) == 9 }),
      // 最接近平方 · 168
      check("q3_076", fn() { assert sqrt(168) == 13 }),
      // 最接近平方 · 169
      check("q3_077", fn() { assert sqrt(169) == 13 }),
      // 最接近平方 · 170
      check("q3_078", fn() { assert sqrt(170) == 13 }),
      // 最接近平方 · 182
      check("q3_079", fn() { assert sqrt(182) == 13 }),
      // 最接近平方 · 183
      check("q3_080", fn() { assert sqrt(183) == 14 }),
      // 最接近平方 · 360
      check("q3_081", fn() { assert sqrt(360) == 19 }),
      // 最接近平方 · 361
      check("q3_082", fn() { assert sqrt(361) == 19 }),
      // 最接近平方 · 362
      check("q3_083", fn() { assert sqrt(362) == 19 }),
      // 最接近平方 · 380
      check("q3_084", fn() { assert sqrt(380) == 19 }),
      // 最接近平方 · 381
      check("q3_085", fn() { assert sqrt(381) == 20 }),
      // 最接近平方 · 624
      check("q3_086", fn() { assert sqrt(624) == 25 }),
      // 最接近平方 · 625
      check("q3_087", fn() { assert sqrt(625) == 25 }),
      // 最接近平方 · 626
      check("q3_088", fn() { assert sqrt(626) == 25 }),
      // 最接近平方 · 650
      check("q3_089", fn() { assert sqrt(650) == 25 }),
      // 最接近平方 · 651
      check("q3_090", fn() { assert sqrt(651) == 26 }),
      // 最接近平方 · 960
      check("q3_091", fn() { assert sqrt(960) == 31 }),
      // 最接近平方 · 961
      check("q3_092", fn() { assert sqrt(961) == 31 }),
      // 最接近平方 · 962
      check("q3_093", fn() { assert sqrt(962) == 31 }),
      // 最接近平方 · 992
      check("q3_094", fn() { assert sqrt(992) == 31 }),
      // 最接近平方 · 993
      check("q3_095", fn() { assert sqrt(993) == 32 }),
    ]),
    question("q4", 0, [
      // 相邻匹配 · []
      check("q4_001", fn() { assert pairs([]) == True }),
      // 相邻匹配 · [0]
      check("q4_002", fn() { assert pairs([0]) == False }),
      // 相邻匹配 · [1]
      check("q4_003", fn() { assert pairs([1]) == False }),
      // 相邻匹配 · [0, 0]
      check("q4_004", fn() { assert pairs([0, 0]) == True }),
      // 相邻匹配 · [0, 1]
      check("q4_005", fn() { assert pairs([0, 1]) == False }),
      // 相邻匹配 · [1, 0]
      check("q4_006", fn() { assert pairs([1, 0]) == False }),
      // 相邻匹配 · [1, 1]
      check("q4_007", fn() { assert pairs([1, 1]) == True }),
      // 相邻匹配 · [0, 0, 0]
      check("q4_008", fn() { assert pairs([0, 0, 0]) == False }),
      // 相邻匹配 · [0, 0, 1]
      check("q4_009", fn() { assert pairs([0, 0, 1]) == False }),
      // 相邻匹配 · [0, 1, 0]
      check("q4_010", fn() { assert pairs([0, 1, 0]) == False }),
      // 相邻匹配 · [0, 1, 1]
      check("q4_011", fn() { assert pairs([0, 1, 1]) == False }),
      // 相邻匹配 · [1, 0, 0]
      check("q4_012", fn() { assert pairs([1, 0, 0]) == False }),
      // 相邻匹配 · [1, 0, 1]
      check("q4_013", fn() { assert pairs([1, 0, 1]) == False }),
      // 相邻匹配 · [1, 1, 0]
      check("q4_014", fn() { assert pairs([1, 1, 0]) == False }),
      // 相邻匹配 · [1, 1, 1]
      check("q4_015", fn() { assert pairs([1, 1, 1]) == False }),
      // 相邻匹配 · [0, 0, 0, 0]
      check("q4_016", fn() { assert pairs([0, 0, 0, 0]) == True }),
      // 相邻匹配 · [0, 0, 0, 1]
      check("q4_017", fn() { assert pairs([0, 0, 0, 1]) == False }),
      // 相邻匹配 · [0, 0, 1, 0]
      check("q4_018", fn() { assert pairs([0, 0, 1, 0]) == False }),
      // 相邻匹配 · [0, 0, 1, 1]
      check("q4_019", fn() { assert pairs([0, 0, 1, 1]) == True }),
      // 相邻匹配 · [0, 1, 0, 0]
      check("q4_020", fn() { assert pairs([0, 1, 0, 0]) == False }),
      // 相邻匹配 · [0, 1, 0, 1]
      check("q4_021", fn() { assert pairs([0, 1, 0, 1]) == False }),
      // 相邻匹配 · [0, 1, 1, 0]
      check("q4_022", fn() { assert pairs([0, 1, 1, 0]) == False }),
      // 相邻匹配 · [0, 1, 1, 1]
      check("q4_023", fn() { assert pairs([0, 1, 1, 1]) == False }),
      // 相邻匹配 · [1, 0, 0, 0]
      check("q4_024", fn() { assert pairs([1, 0, 0, 0]) == False }),
      // 相邻匹配 · [1, 0, 0, 1]
      check("q4_025", fn() { assert pairs([1, 0, 0, 1]) == False }),
      // 相邻匹配 · [1, 0, 1, 0]
      check("q4_026", fn() { assert pairs([1, 0, 1, 0]) == False }),
      // 相邻匹配 · [1, 0, 1, 1]
      check("q4_027", fn() { assert pairs([1, 0, 1, 1]) == False }),
      // 相邻匹配 · [1, 1, 0, 0]
      check("q4_028", fn() { assert pairs([1, 1, 0, 0]) == True }),
      // 相邻匹配 · [1, 1, 0, 1]
      check("q4_029", fn() { assert pairs([1, 1, 0, 1]) == False }),
      // 相邻匹配 · [1, 1, 1, 0]
      check("q4_030", fn() { assert pairs([1, 1, 1, 0]) == False }),
      // 相邻匹配 · [1, 1, 1, 1]
      check("q4_031", fn() { assert pairs([1, 1, 1, 1]) == True }),
      // 相邻匹配 · [0, 0, 0, 0, 0]
      check("q4_032", fn() { assert pairs([0, 0, 0, 0, 0]) == False }),
      // 相邻匹配 · [0, 0, 0, 0, 1]
      check("q4_033", fn() { assert pairs([0, 0, 0, 0, 1]) == False }),
      // 相邻匹配 · [0, 0, 0, 1, 0]
      check("q4_034", fn() { assert pairs([0, 0, 0, 1, 0]) == False }),
      // 相邻匹配 · [0, 0, 0, 1, 1]
      check("q4_035", fn() { assert pairs([0, 0, 0, 1, 1]) == False }),
      // 相邻匹配 · [0, 0, 1, 0, 0]
      check("q4_036", fn() { assert pairs([0, 0, 1, 0, 0]) == False }),
      // 相邻匹配 · [0, 0, 1, 0, 1]
      check("q4_037", fn() { assert pairs([0, 0, 1, 0, 1]) == False }),
      // 相邻匹配 · [0, 0, 1, 1, 0]
      check("q4_038", fn() { assert pairs([0, 0, 1, 1, 0]) == False }),
      // 相邻匹配 · [0, 0, 1, 1, 1]
      check("q4_039", fn() { assert pairs([0, 0, 1, 1, 1]) == False }),
      // 相邻匹配 · [0, 1, 0, 0, 0]
      check("q4_040", fn() { assert pairs([0, 1, 0, 0, 0]) == False }),
      // 相邻匹配 · [0, 1, 0, 0, 1]
      check("q4_041", fn() { assert pairs([0, 1, 0, 0, 1]) == False }),
      // 相邻匹配 · [0, 1, 0, 1, 0]
      check("q4_042", fn() { assert pairs([0, 1, 0, 1, 0]) == False }),
      // 相邻匹配 · [0, 1, 0, 1, 1]
      check("q4_043", fn() { assert pairs([0, 1, 0, 1, 1]) == False }),
      // 相邻匹配 · [0, 1, 1, 0, 0]
      check("q4_044", fn() { assert pairs([0, 1, 1, 0, 0]) == False }),
      // 相邻匹配 · [0, 1, 1, 0, 1]
      check("q4_045", fn() { assert pairs([0, 1, 1, 0, 1]) == False }),
      // 相邻匹配 · [0, 1, 1, 1, 0]
      check("q4_046", fn() { assert pairs([0, 1, 1, 1, 0]) == False }),
      // 相邻匹配 · [0, 1, 1, 1, 1]
      check("q4_047", fn() { assert pairs([0, 1, 1, 1, 1]) == False }),
      // 相邻匹配 · [1, 0, 0, 0, 0]
      check("q4_048", fn() { assert pairs([1, 0, 0, 0, 0]) == False }),
      // 相邻匹配 · [1, 0, 0, 0, 1]
      check("q4_049", fn() { assert pairs([1, 0, 0, 0, 1]) == False }),
      // 相邻匹配 · [1, 0, 0, 1, 0]
      check("q4_050", fn() { assert pairs([1, 0, 0, 1, 0]) == False }),
      // 相邻匹配 · [1, 0, 0, 1, 1]
      check("q4_051", fn() { assert pairs([1, 0, 0, 1, 1]) == False }),
      // 相邻匹配 · [1, 0, 1, 0, 0]
      check("q4_052", fn() { assert pairs([1, 0, 1, 0, 0]) == False }),
      // 相邻匹配 · [1, 0, 1, 0, 1]
      check("q4_053", fn() { assert pairs([1, 0, 1, 0, 1]) == False }),
      // 相邻匹配 · [1, 0, 1, 1, 0]
      check("q4_054", fn() { assert pairs([1, 0, 1, 1, 0]) == False }),
      // 相邻匹配 · [1, 0, 1, 1, 1]
      check("q4_055", fn() { assert pairs([1, 0, 1, 1, 1]) == False }),
      // 相邻匹配 · [1, 1, 0, 0, 0]
      check("q4_056", fn() { assert pairs([1, 1, 0, 0, 0]) == False }),
      // 相邻匹配 · [1, 1, 0, 0, 1]
      check("q4_057", fn() { assert pairs([1, 1, 0, 0, 1]) == False }),
      // 相邻匹配 · [1, 1, 0, 1, 0]
      check("q4_058", fn() { assert pairs([1, 1, 0, 1, 0]) == False }),
      // 相邻匹配 · [1, 1, 0, 1, 1]
      check("q4_059", fn() { assert pairs([1, 1, 0, 1, 1]) == False }),
      // 相邻匹配 · [1, 1, 1, 0, 0]
      check("q4_060", fn() { assert pairs([1, 1, 1, 0, 0]) == False }),
      // 相邻匹配 · [1, 1, 1, 0, 1]
      check("q4_061", fn() { assert pairs([1, 1, 1, 0, 1]) == False }),
      // 相邻匹配 · [1, 1, 1, 1, 0]
      check("q4_062", fn() { assert pairs([1, 1, 1, 1, 0]) == False }),
      // 相邻匹配 · [1, 1, 1, 1, 1]
      check("q4_063", fn() { assert pairs([1, 1, 1, 1, 1]) == False }),
      // 泛型与长列表 · ["x","x","y","y"]
      check("q4_064", fn() { assert pairs(["x","x","y","y"]) == True }),
      // 泛型与长列表 · [False,True,True,False]
      check("q4_065", fn() { assert pairs([False,True,True,False]) == False }),
      // 泛型与长列表 · [[1],[1],[],[]]
      check("q4_066", fn() { assert pairs([[1],[1],[],[]]) == True }),
      // 泛型与长列表 · [[1],[2]]
      check("q4_067", fn() { assert pairs([[1],[2]]) == False }),
      // 泛型与长列表 · [1,1,2,2,3,3,4,5]
      check("q4_068", fn() { assert pairs([1,1,2,2,3,3,4,5]) == False }),
    ]),
    question("q5", 0, [
      // 严格递增 · []
      check("q5_001", fn() { assert longest_increasing([]) == [] }),
      // 严格递增 · [-1]
      check("q5_002", fn() { assert longest_increasing([-1]) == [-1] }),
      // 严格递增 · [0, 0]
      check("q5_003", fn() { assert longest_increasing([0, 0]) == [0] }),
      // 严格递增 · [3, 3, 3]
      check("q5_004", fn() { assert longest_increasing([3, 3, 3]) == [3] }),
      // 严格递增 · [-4, -2, 0, 2]
      check("q5_005", fn() { assert longest_increasing([-4, -2, 0, 2]) == [-4, -2, 0, 2] }),
      // 严格递增 · [4, 1, 2, 3]
      check("q5_006", fn() { assert longest_increasing([4, 1, 2, 3]) == [1, 2, 3] }),
      // 严格递增 · [0, 2, 2, 4]
      check("q5_007", fn() { assert longest_increasing([0, 2, 2, 4]) == [0, 2, 4] }),
      // 严格递增 · [8, -3, 1, -2, -1, 0, 4]
      check("q5_008", fn() { assert longest_increasing([8, -3, 1, -2, -1, 0, 4]) == [-3, -2, -1, 0, 4] }),
      // 严格递增 · [0, 8, 0, 3, -5, 8]
      check("q5_009", fn() { assert longest_increasing([0, 8, 0, 3, -5, 8]) == [0, 3, 8] }),
      // 严格递增 · [-5, 3, 4, 4, 7, -1]
      check("q5_010", fn() { assert longest_increasing([-5, 3, 4, 4, 7, -1]) == [-5, 3, 4, 7] }),
      // 严格递增 · [-8, -7, -1, -5, -3, -2, 0, 4]
      check("q5_011", fn() { assert longest_increasing([-8, -7, -1, -5, -3, -2, 0, 4]) == [-8, -7, -5, -3, -2, 0, 4] }),
      // 严格递增 · [-2, 8, 8, -3, -8, -4, 1, -5, -8, 3]
      check("q5_012", fn() { assert longest_increasing([-2, 8, 8, -3, -8, -4, 1, -5, -8, 3]) == [-8, -4, 1, 3] }),
      // 严格递增 · [-4, 3, -3, 0, -8, -8, 9]
      check("q5_013", fn() { assert longest_increasing([-4, 3, -3, 0, -8, -8, 9]) == [-4, -3, 0, 9] }),
      // 严格递增 · [-9, 2, -2, 9, 9, 1, -9, 5]
      check("q5_014", fn() { assert longest_increasing([-9, 2, -2, 9, 9, 1, -9, 5]) == [-9, -2, 1, 5] }),
      // 严格递增 · [-2, 4, -9, 6, 7, -9]
      check("q5_015", fn() { assert longest_increasing([-2, 4, -9, 6, 7, -9]) == [-2, 4, 6, 7] }),
      // 严格递增 · [7, 5, 5, 5, -9, 2]
      check("q5_016", fn() { assert longest_increasing([7, 5, 5, 5, -9, 2]) == [-9, 2] }),
      // 严格递增 · [4, 1, -8, 5, 9, -3, 4, 8, -3, -2]
      check("q5_017", fn() { assert longest_increasing([4, 1, -8, 5, 9, -3, 4, 8, -3, -2]) == [-8, -3, 4, 8] }),
      // 严格递增 · [3, 8, -2, -5, -4, 9, -9, -1, 1, -4]
      check("q5_018", fn() { assert longest_increasing([3, 8, -2, -5, -4, 9, -9, -1, 1, -4]) == [-5, -4, -1, 1] }),
      // 严格递增 · [-7, 1, -7, -3, 3, -2, -8, -7, -4, -3]
      check("q5_019", fn() { assert longest_increasing([-7, 1, -7, -3, 3, -2, -8, -7, -4, -3]) == [-8, -7, -4, -3] }),
      // 严格递增 · [9, 3, -8, -3]
      check("q5_020", fn() { assert longest_increasing([9, 3, -8, -3]) == [-8, -3] }),
      // 严格递增 · [6, 0, -9, 9, -6, 2, 3]
      check("q5_021", fn() { assert longest_increasing([6, 0, -9, 9, -6, 2, 3]) == [-9, -6, 2, 3] }),
      // 严格递增 · [-9, 9, 4, 7, 8, 7, -4]
      check("q5_022", fn() { assert longest_increasing([-9, 9, 4, 7, 8, 7, -4]) == [-9, 4, 7, 8] }),
      // 严格递增 · [0, -6, 0, -9, 3]
      check("q5_023", fn() { assert longest_increasing([0, -6, 0, -9, 3]) == [-6, 0, 3] }),
      // 严格递增 · [7, 4, -2, -2, -9, 2, -6, 1, 8, 0]
      check("q5_024", fn() { assert longest_increasing([7, 4, -2, -2, -9, 2, -6, 1, 8, 0]) == [-9, -6, 1, 8] }),
      // 严格递增 · [4, 4, 9, -8, 3, 4, -2]
      check("q5_025", fn() { assert longest_increasing([4, 4, 9, -8, 3, 4, -2]) == [-8, 3, 4] }),
      // 严格递增 · [1, -8, -2, 2, 4, -7, -8, -5]
      check("q5_026", fn() { assert longest_increasing([1, -8, -2, 2, 4, -7, -8, -5]) == [-8, -2, 2, 4] }),
      // 严格递增 · [-4, 9, 2, -5, 4, -5]
      check("q5_027", fn() { assert longest_increasing([-4, 9, 2, -5, 4, -5]) == [-4, 2, 4] }),
      // 严格递增 · [-2, -6, -4, 7]
      check("q5_028", fn() { assert longest_increasing([-2, -6, -4, 7]) == [-6, -4, 7] }),
      // 严格递增 · [2, 7, 0, -1]
      check("q5_029", fn() { assert longest_increasing([2, 7, 0, -1]) == [2, 7] }),
      // 严格递增 · [3, 7, 7, -8, -4, -1, 1, -5, 1]
      check("q5_030", fn() { assert longest_increasing([3, 7, 7, -8, -4, -1, 1, -5, 1]) == [-8, -4, -1, 1] }),
      // 严格递增 · [-6, -8, -6, -4, 9, -8]
      check("q5_031", fn() { assert longest_increasing([-6, -8, -6, -4, 9, -8]) == [-8, -6, -4, 9] }),
      // 严格递增 · [6, -3, 3, 7, 8, -8, 0, -7, 9]
      check("q5_032", fn() { assert longest_increasing([6, -3, 3, 7, 8, -8, 0, -7, 9]) == [-3, 3, 7, 8, 9] }),
      // 严格递增 · [4, -9, 3, 4, 2, -7, -6, -4]
      check("q5_033", fn() { assert longest_increasing([4, -9, 3, 4, 2, -7, -6, -4]) == [-9, -7, -6, -4] }),
      // 严格递增 · [6, -5, -4, 7, 9, 4, -7]
      check("q5_034", fn() { assert longest_increasing([6, -5, -4, 7, 9, 4, -7]) == [-5, -4, 7, 9] }),
      // 严格递增 · [5, 0, 1, 7]
      check("q5_035", fn() { assert longest_increasing([5, 0, 1, 7]) == [0, 1, 7] }),
      // 严格递增 · [2, 6, -1, -7]
      check("q5_036", fn() { assert longest_increasing([2, 6, -1, -7]) == [2, 6] }),
      // 严格递增 · [3, -7, 0, 2, -1, -3, 6]
      check("q5_037", fn() { assert longest_increasing([3, -7, 0, 2, -1, -3, 6]) == [-7, 0, 2, 6] }),
      // 严格递增 · [-7, 5, 6, 5, -1, -1, 8, -4, 0, -6]
      check("q5_038", fn() { assert longest_increasing([-7, 5, 6, 5, -1, -1, 8, -4, 0, -6]) == [-7, 5, 6, 8] }),
      // 严格递增 · [9, -3, -2, 1]
      check("q5_039", fn() { assert longest_increasing([9, -3, -2, 1]) == [-3, -2, 1] }),
      // 严格递增 · [4, 3, -5, 0, -7, -5, -1]
      check("q5_040", fn() { assert longest_increasing([4, 3, -5, 0, -7, -5, -1]) == [-7, -5, -1] }),
      // 严格递增 · [-6, 6, 9, 4, 2, -5, 1, 9, 3, 8]
      check("q5_041", fn() { assert longest_increasing([-6, 6, 9, 4, 2, -5, 1, 9, 3, 8]) == [-6, -5, 1, 3, 8] }),
      // 严格递增 · [1, 6, 9, -5, -5, -6]
      check("q5_042", fn() { assert longest_increasing([1, 6, 9, -5, -5, -6]) == [1, 6, 9] }),
      // 严格递增 · [4, 6, -4, -8]
      check("q5_043", fn() { assert longest_increasing([4, 6, -4, -8]) == [4, 6] }),
      // 严格递增 · [-6, 2, 6, 9, -9, -7, 5, 3, 3, -6]
      check("q5_044", fn() { assert longest_increasing([-6, 2, 6, 9, -9, -7, 5, 3, 3, -6]) == [-6, 2, 6, 9] }),
      // 严格递增 · [-1, 1, -9, -2, -3, -2, 1, 6, 6, 0]
      check("q5_045", fn() { assert longest_increasing([-1, 1, -9, -2, -3, -2, 1, 6, 6, 0]) == [-9, -3, -2, 1, 6] }),
      // 严格递增 · [6, -2, 0, -3, 5, 9, -7, 9, -6]
      check("q5_046", fn() { assert longest_increasing([6, -2, 0, -3, 5, 9, -7, 9, -6]) == [-2, 0, 5, 9] }),
      // 严格递增 · [-3, 2, 3, 8, 0, 2, -3, -9]
      check("q5_047", fn() { assert longest_increasing([-3, 2, 3, 8, 0, 2, -3, -9]) == [-3, 2, 3, 8] }),
      // 严格递增 · [-6, 8, 7, -4, 8, -1, -7, 8, -4]
      check("q5_048", fn() { assert longest_increasing([-6, 8, 7, -4, 8, -1, -7, 8, -4]) == [-6, -4, -1, 8] }),
      // 严格递增 · [-7, -7, -6, -1, 6, 8, -6, -9, 2, -6]
      check("q5_049", fn() { assert longest_increasing([-7, -7, -6, -1, 6, 8, -6, -9, 2, -6]) == [-7, -6, -1, 6, 8] }),
      // 严格递增 · [0, 3, 8, -2]
      check("q5_050", fn() { assert longest_increasing([0, 3, 8, -2]) == [0, 3, 8] }),
      // 严格递增 · [-6, 4, -6, 1, -4, -3, -5]
      check("q5_051", fn() { assert longest_increasing([-6, 4, -6, 1, -4, -3, -5]) == [-6, -4, -3] }),
      // 严格递增 · [7, -6, -6, 2]
      check("q5_052", fn() { assert longest_increasing([7, -6, -6, 2]) == [-6, 2] }),
      // 严格递增 · [-8, 6, 2, 3]
      check("q5_053", fn() { assert longest_increasing([-8, 6, 2, 3]) == [-8, 2, 3] }),
      // 严格递增 · [-4, 7, -1, 0]
      check("q5_054", fn() { assert longest_increasing([-4, 7, -1, 0]) == [-4, -1, 0] }),
      // 严格递增 · [5, -3, -1, 9, 1, 7, 7, 8]
      check("q5_055", fn() { assert longest_increasing([5, -3, -1, 9, 1, 7, 7, 8]) == [-3, -1, 1, 7, 8] }),
      // 严格递增 · [5, -9, 1, 5]
      check("q5_056", fn() { assert longest_increasing([5, -9, 1, 5]) == [-9, 1, 5] }),
      // 严格递增 · [-8, -3, -9, -1, -8, 8, -1]
      check("q5_057", fn() { assert longest_increasing([-8, -3, -9, -1, -8, 8, -1]) == [-8, -3, -1, 8] }),
      // 严格递增 · [-2, -8, -7, 0, -7]
      check("q5_058", fn() { assert longest_increasing([-2, -8, -7, 0, -7]) == [-8, -7, 0] }),
      // 严格递增 · [8, 7, 8, 9, 0, -6, 7, 5, -7, -4]
      check("q5_059", fn() { assert longest_increasing([8, 7, 8, 9, 0, -6, 7, 5, -7, -4]) == [7, 8, 9] }),
      // 严格递增 · [-6, -4, 8, -8, -2, 6, 8, 3]
      check("q5_060", fn() { assert longest_increasing([-6, -4, 8, -8, -2, 6, 8, 3]) == [-6, -4, -2, 6, 8] }),
      // 严格递增 · [2, 5, -4, -6]
      check("q5_061", fn() { assert longest_increasing([2, 5, -4, -6]) == [2, 5] }),
      // 严格递增 · [5, -8, -4, 7, 0, -8, -7, 1, 1]
      check("q5_062", fn() { assert longest_increasing([5, -8, -4, 7, 0, -8, -7, 1, 1]) == [-8, -4, 0, 1] }),
      // 严格递增 · [-2, 9, 5, 9, 1]
      check("q5_063", fn() { assert longest_increasing([-2, 9, 5, 9, 1]) == [-2, 5, 9] }),
      // 严格递增 · [4, -3, 7, -2, 0, -6]
      check("q5_064", fn() { assert longest_increasing([4, -3, 7, -2, 0, -6]) == [-3, -2, 0] }),
      // 严格递增 · [-3, 7, 7, -8, 9]
      check("q5_065", fn() { assert longest_increasing([-3, 7, 7, -8, 9]) == [-3, 7, 9] }),
      // 严格递增 · [3, -5, 2, 6]
      check("q5_066", fn() { assert longest_increasing([3, -5, 2, 6]) == [-5, 2, 6] }),
      // 严格递增 · [6, 4, -8, 5, 1, 0, -4, -1]
      check("q5_067", fn() { assert longest_increasing([6, 4, -8, 5, 1, 0, -4, -1]) == [-8, -4, -1] }),
      // 严格递增 · [-7, -3, 4, -7, 4, 7, 4, -7]
      check("q5_068", fn() { assert longest_increasing([-7, -3, 4, -7, 4, 7, 4, -7]) == [-7, -3, 4, 7] }),
      // 严格递增 · [-9, 2, 2, 3]
      check("q5_069", fn() { assert longest_increasing([-9, 2, 2, 3]) == [-9, 2, 3] }),
      // 严格递增 · [-9, -5, -2, 1, -6, -2, 7, -6]
      check("q5_070", fn() { assert longest_increasing([-9, -5, -2, 1, -6, -2, 7, -6]) == [-9, -5, -2, 1, 7] }),
      // 严格递增 · [-8, 2, 7, -7]
      check("q5_071", fn() { assert longest_increasing([-8, 2, 7, -7]) == [-8, 2, 7] }),
      // 严格递增 · [1, 4, 0, 9, -8, 3]
      check("q5_072", fn() { assert longest_increasing([1, 4, 0, 9, -8, 3]) == [1, 4, 9] }),
      // 严格递增 · [-9, 6, 9, 4, 1, -6]
      check("q5_073", fn() { assert longest_increasing([-9, 6, 9, 4, 1, -6]) == [-9, 6, 9] }),
      // 严格递增 · [9, -6, -4, -6, 9, -4]
      check("q5_074", fn() { assert longest_increasing([9, -6, -4, -6, 9, -4]) == [-6, -4, 9] }),
      // 严格递增 · [-7, 8, -2, -1, -6]
      check("q5_075", fn() { assert longest_increasing([-7, 8, -2, -1, -6]) == [-7, -2, -1] }),
      // 严格递增 · [-7, 0, 2, -2, 7, -7, -1, 8, 0]
      check("q5_076", fn() { assert longest_increasing([-7, 0, 2, -2, 7, -7, -1, 8, 0]) == [-7, 0, 2, 7, 8] }),
      // 严格递增 · [-3, -7, -3, 3, -5]
      check("q5_077", fn() { assert longest_increasing([-3, -7, -3, 3, -5]) == [-7, -3, 3] }),
      // 严格递增 · [-2, 9, 4, 3, 4, -3, 9, -2, 9, 1]
      check("q5_078", fn() { assert longest_increasing([-2, 9, 4, 3, 4, -3, 9, -2, 9, 1]) == [-2, 3, 4, 9] }),
      // 严格递增 · [-8, 0, 0, 3, 7, 1, -6]
      check("q5_079", fn() { assert longest_increasing([-8, 0, 0, 3, 7, 1, -6]) == [-8, 0, 3, 7] }),
      // 严格递增 · [8, 5, 7, -8, 0, 5, -3, -4, 9, 2]
      check("q5_080", fn() { assert longest_increasing([8, 5, 7, -8, 0, 5, -3, -4, 9, 2]) == [-8, 0, 5, 9] }),
    ]),
  ])
}
