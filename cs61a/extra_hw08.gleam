//// MoGrade · 本地加测。由 generate_gleam.py 生成。
import grader.{question, check}
import gleam/dict
import gleam/list
import gleam/string
import hw08.{Add, Sub, Mul, Div, N, Var, Binary, UserFn, NameNotFound, WrongArgumentCount,
  DuplicateParameterNames, VariablesNotBound, to_string, eval, find_duplicates,
  find_unbound, make_fn, apply}

fn distinct(xs: List(String)) {
  xs |> list.unique |> list.sort(string.compare)
}

pub fn main() {
  grader.main([
    question("q1", 0, [
      // 整数转字符串 · -1234
      check("q1_001", fn() { assert to_string(N(-1234)) == "-1234" }),
      // 整数转字符串 · -1
      check("q1_002", fn() { assert to_string(N(-1)) == "-1" }),
      // 整数转字符串 · 0
      check("q1_003", fn() { assert to_string(N(0)) == "0" }),
      // 整数转字符串 · 42
      check("q1_004", fn() { assert to_string(N(42)) == "42" }),
      // 整数转字符串 · 10001
      check("q1_005", fn() { assert to_string(N(10001)) == "10001" }),
      // 变量名 · a
      check("q1_006", fn() { assert to_string(Var("a")) == "a" }),
      // 变量名 · b
      check("q1_007", fn() { assert to_string(Var("b")) == "b" }),
      // 变量名 · m
      check("q1_008", fn() { assert to_string(Var("m")) == "m" }),
      // 变量名 · n
      check("q1_009", fn() { assert to_string(Var("n")) == "n" }),
      // 变量名 · x
      check("q1_010", fn() { assert to_string(Var("x")) == "x" }),
      // 变量名 · y
      check("q1_011", fn() { assert to_string(Var("y")) == "y" }),
      // 变量名 · z
      check("q1_012", fn() { assert to_string(Var("z")) == "z" }),
      // 括号与空格 · (-7 + 3)
      check("q1_013", fn() { assert to_string(Binary(Add, N(-7), N(3))) == "(-7 + 3)" }),
      // 括号与空格 · (0 + 4)
      check("q1_014", fn() { assert to_string(Binary(Add, N(0), N(4))) == "(0 + 4)" }),
      // 括号与空格 · (7 + 0)
      check("q1_015", fn() { assert to_string(Binary(Add, N(7), N(0))) == "(7 + 0)" }),
      // 括号与空格 · (0 + 0)
      check("q1_016", fn() { assert to_string(Binary(Add, N(0), N(0))) == "(0 + 0)" }),
      // 括号与空格 · (2 + -3)
      check("q1_017", fn() { assert to_string(Binary(Add, N(2), N(-3))) == "(2 + -3)" }),
      // 括号与空格 · (-12 + -4)
      check("q1_018", fn() { assert to_string(Binary(Add, N(-12), N(-4))) == "(-12 + -4)" }),
      // 括号与空格 · (13 + 2)
      check("q1_019", fn() { assert to_string(Binary(Add, N(13), N(2))) == "(13 + 2)" }),
      // 括号与空格 · (6 + 6)
      check("q1_020", fn() { assert to_string(Binary(Add, N(6), N(6))) == "(6 + 6)" }),
      // 嵌套 · ((x + 2) + (4 + y))
      check("q1_021", fn() { assert to_string(Binary(Add, Binary(Add, Var("x"), N(2)), Binary(Add, N(4), Var("y")))) == "((x + 2) + (4 + y))" }),
      // 嵌套 · ((x - 2) + (4 - y))
      check("q1_022", fn() { assert to_string(Binary(Add, Binary(Sub, Var("x"), N(2)), Binary(Sub, N(4), Var("y")))) == "((x - 2) + (4 - y))" }),
      // 嵌套 · ((x * 2) + (4 * y))
      check("q1_023", fn() { assert to_string(Binary(Add, Binary(Mul, Var("x"), N(2)), Binary(Mul, N(4), Var("y")))) == "((x * 2) + (4 * y))" }),
      // 嵌套 · ((x / 2) + (4 / y))
      check("q1_024", fn() { assert to_string(Binary(Add, Binary(Div, Var("x"), N(2)), Binary(Div, N(4), Var("y")))) == "((x / 2) + (4 / y))" }),
      // 括号与空格 · (-7 - 3)
      check("q1_025", fn() { assert to_string(Binary(Sub, N(-7), N(3))) == "(-7 - 3)" }),
      // 括号与空格 · (0 - 4)
      check("q1_026", fn() { assert to_string(Binary(Sub, N(0), N(4))) == "(0 - 4)" }),
      // 括号与空格 · (7 - 0)
      check("q1_027", fn() { assert to_string(Binary(Sub, N(7), N(0))) == "(7 - 0)" }),
      // 括号与空格 · (0 - 0)
      check("q1_028", fn() { assert to_string(Binary(Sub, N(0), N(0))) == "(0 - 0)" }),
      // 括号与空格 · (2 - -3)
      check("q1_029", fn() { assert to_string(Binary(Sub, N(2), N(-3))) == "(2 - -3)" }),
      // 括号与空格 · (-12 - -4)
      check("q1_030", fn() { assert to_string(Binary(Sub, N(-12), N(-4))) == "(-12 - -4)" }),
      // 括号与空格 · (13 - 2)
      check("q1_031", fn() { assert to_string(Binary(Sub, N(13), N(2))) == "(13 - 2)" }),
      // 括号与空格 · (6 - 6)
      check("q1_032", fn() { assert to_string(Binary(Sub, N(6), N(6))) == "(6 - 6)" }),
      // 嵌套 · ((x + 2) - (4 + y))
      check("q1_033", fn() { assert to_string(Binary(Sub, Binary(Add, Var("x"), N(2)), Binary(Add, N(4), Var("y")))) == "((x + 2) - (4 + y))" }),
      // 嵌套 · ((x - 2) - (4 - y))
      check("q1_034", fn() { assert to_string(Binary(Sub, Binary(Sub, Var("x"), N(2)), Binary(Sub, N(4), Var("y")))) == "((x - 2) - (4 - y))" }),
      // 嵌套 · ((x * 2) - (4 * y))
      check("q1_035", fn() { assert to_string(Binary(Sub, Binary(Mul, Var("x"), N(2)), Binary(Mul, N(4), Var("y")))) == "((x * 2) - (4 * y))" }),
      // 嵌套 · ((x / 2) - (4 / y))
      check("q1_036", fn() { assert to_string(Binary(Sub, Binary(Div, Var("x"), N(2)), Binary(Div, N(4), Var("y")))) == "((x / 2) - (4 / y))" }),
      // 括号与空格 · (-7 * 3)
      check("q1_037", fn() { assert to_string(Binary(Mul, N(-7), N(3))) == "(-7 * 3)" }),
      // 括号与空格 · (0 * 4)
      check("q1_038", fn() { assert to_string(Binary(Mul, N(0), N(4))) == "(0 * 4)" }),
      // 括号与空格 · (7 * 0)
      check("q1_039", fn() { assert to_string(Binary(Mul, N(7), N(0))) == "(7 * 0)" }),
      // 括号与空格 · (0 * 0)
      check("q1_040", fn() { assert to_string(Binary(Mul, N(0), N(0))) == "(0 * 0)" }),
      // 括号与空格 · (2 * -3)
      check("q1_041", fn() { assert to_string(Binary(Mul, N(2), N(-3))) == "(2 * -3)" }),
      // 括号与空格 · (-12 * -4)
      check("q1_042", fn() { assert to_string(Binary(Mul, N(-12), N(-4))) == "(-12 * -4)" }),
      // 括号与空格 · (13 * 2)
      check("q1_043", fn() { assert to_string(Binary(Mul, N(13), N(2))) == "(13 * 2)" }),
      // 括号与空格 · (6 * 6)
      check("q1_044", fn() { assert to_string(Binary(Mul, N(6), N(6))) == "(6 * 6)" }),
      // 嵌套 · ((x + 2) * (4 + y))
      check("q1_045", fn() { assert to_string(Binary(Mul, Binary(Add, Var("x"), N(2)), Binary(Add, N(4), Var("y")))) == "((x + 2) * (4 + y))" }),
      // 嵌套 · ((x - 2) * (4 - y))
      check("q1_046", fn() { assert to_string(Binary(Mul, Binary(Sub, Var("x"), N(2)), Binary(Sub, N(4), Var("y")))) == "((x - 2) * (4 - y))" }),
      // 嵌套 · ((x * 2) * (4 * y))
      check("q1_047", fn() { assert to_string(Binary(Mul, Binary(Mul, Var("x"), N(2)), Binary(Mul, N(4), Var("y")))) == "((x * 2) * (4 * y))" }),
      // 嵌套 · ((x / 2) * (4 / y))
      check("q1_048", fn() { assert to_string(Binary(Mul, Binary(Div, Var("x"), N(2)), Binary(Div, N(4), Var("y")))) == "((x / 2) * (4 / y))" }),
      // 括号与空格 · (-7 / 3)
      check("q1_049", fn() { assert to_string(Binary(Div, N(-7), N(3))) == "(-7 / 3)" }),
      // 括号与空格 · (0 / 4)
      check("q1_050", fn() { assert to_string(Binary(Div, N(0), N(4))) == "(0 / 4)" }),
      // 括号与空格 · (7 / 0)
      check("q1_051", fn() { assert to_string(Binary(Div, N(7), N(0))) == "(7 / 0)" }),
      // 括号与空格 · (0 / 0)
      check("q1_052", fn() { assert to_string(Binary(Div, N(0), N(0))) == "(0 / 0)" }),
      // 括号与空格 · (2 / -3)
      check("q1_053", fn() { assert to_string(Binary(Div, N(2), N(-3))) == "(2 / -3)" }),
      // 括号与空格 · (-12 / -4)
      check("q1_054", fn() { assert to_string(Binary(Div, N(-12), N(-4))) == "(-12 / -4)" }),
      // 括号与空格 · (13 / 2)
      check("q1_055", fn() { assert to_string(Binary(Div, N(13), N(2))) == "(13 / 2)" }),
      // 括号与空格 · (6 / 6)
      check("q1_056", fn() { assert to_string(Binary(Div, N(6), N(6))) == "(6 / 6)" }),
      // 嵌套 · ((x + 2) / (4 + y))
      check("q1_057", fn() { assert to_string(Binary(Div, Binary(Add, Var("x"), N(2)), Binary(Add, N(4), Var("y")))) == "((x + 2) / (4 + y))" }),
      // 嵌套 · ((x - 2) / (4 - y))
      check("q1_058", fn() { assert to_string(Binary(Div, Binary(Sub, Var("x"), N(2)), Binary(Sub, N(4), Var("y")))) == "((x - 2) / (4 - y))" }),
      // 嵌套 · ((x * 2) / (4 * y))
      check("q1_059", fn() { assert to_string(Binary(Div, Binary(Mul, Var("x"), N(2)), Binary(Mul, N(4), Var("y")))) == "((x * 2) / (4 * y))" }),
      // 嵌套 · ((x / 2) / (4 / y))
      check("q1_060", fn() { assert to_string(Binary(Div, Binary(Div, Var("x"), N(2)), Binary(Div, N(4), Var("y")))) == "((x / 2) / (4 / y))" }),
    ]),
    question("q2", 0, [
      // 常量求值 · -1234
      check("q2_001", fn() { assert eval(N(-1234), dict.new()) == Ok(-1234) }),
      // 常量求值 · -1
      check("q2_002", fn() { assert eval(N(-1), dict.new()) == Ok(-1) }),
      // 常量求值 · 0
      check("q2_003", fn() { assert eval(N(0), dict.new()) == Ok(0) }),
      // 常量求值 · 42
      check("q2_004", fn() { assert eval(N(42), dict.new()) == Ok(42) }),
      // 常量求值 · 10001
      check("q2_005", fn() { assert eval(N(10001), dict.new()) == Ok(10001) }),
      // 缺少绑定 · a
      check("q2_006", fn() { assert eval(Var("a"), dict.new()) == Error(NameNotFound("a")) }),
      // 缺少绑定 · b
      check("q2_007", fn() { assert eval(Var("b"), dict.new()) == Error(NameNotFound("b")) }),
      // 缺少绑定 · m
      check("q2_008", fn() { assert eval(Var("m"), dict.new()) == Error(NameNotFound("m")) }),
      // 缺少绑定 · n
      check("q2_009", fn() { assert eval(Var("n"), dict.new()) == Error(NameNotFound("n")) }),
      // 缺少绑定 · x
      check("q2_010", fn() { assert eval(Var("x"), dict.new()) == Error(NameNotFound("x")) }),
      // 缺少绑定 · y
      check("q2_011", fn() { assert eval(Var("y"), dict.new()) == Error(NameNotFound("y")) }),
      // 缺少绑定 · z
      check("q2_012", fn() { assert eval(Var("z"), dict.new()) == Error(NameNotFound("z")) }),
      // 整数计算 · (-7 + 3)
      check("q2_013", fn() { assert eval(Binary(Add, N(-7), N(3)), dict.new()) == Ok(-4) }),
      // 整数计算 · (0 + 4)
      check("q2_014", fn() { assert eval(Binary(Add, N(0), N(4)), dict.new()) == Ok(4) }),
      // 整数计算 · (7 + 0)
      check("q2_015", fn() { assert eval(Binary(Add, N(7), N(0)), dict.new()) == Ok(7) }),
      // 整数计算 · (0 + 0)
      check("q2_016", fn() { assert eval(Binary(Add, N(0), N(0)), dict.new()) == Ok(0) }),
      // 整数计算 · (2 + -3)
      check("q2_017", fn() { assert eval(Binary(Add, N(2), N(-3)), dict.new()) == Ok(-1) }),
      // 整数计算 · (-12 + -4)
      check("q2_018", fn() { assert eval(Binary(Add, N(-12), N(-4)), dict.new()) == Ok(-16) }),
      // 整数计算 · (13 + 2)
      check("q2_019", fn() { assert eval(Binary(Add, N(13), N(2)), dict.new()) == Ok(15) }),
      // 整数计算 · (6 + 6)
      check("q2_020", fn() { assert eval(Binary(Add, N(6), N(6)), dict.new()) == Ok(12) }),
      // 嵌套 · ((x + 2) + (4 + y))
      check("q2_021", fn() { assert eval(Binary(Add, Binary(Add, Var("x"), N(2)), Binary(Add, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(16) }),
      // 嵌套 · ((x - 2) + (4 - y))
      check("q2_022", fn() { assert eval(Binary(Add, Binary(Sub, Var("x"), N(2)), Binary(Sub, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(6) }),
      // 嵌套 · ((x * 2) + (4 * y))
      check("q2_023", fn() { assert eval(Binary(Add, Binary(Mul, Var("x"), N(2)), Binary(Mul, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(26) }),
      // 嵌套 · ((x / 2) + (4 / y))
      check("q2_024", fn() { assert eval(Binary(Add, Binary(Div, Var("x"), N(2)), Binary(Div, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(4) }),
      // 错误传播 · x + (a + 1)
      check("q2_025", fn() { assert eval(Binary(Add, Var("x"), Binary(Add, Var("a"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("a")) }),
      // 错误传播 · z + (y + 1)
      check("q2_026", fn() { assert eval(Binary(Add, Var("z"), Binary(Add, Var("y"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("z")) }),
      // 错误传播 · b + (a + 1)
      check("q2_027", fn() { assert eval(Binary(Add, Var("b"), Binary(Add, Var("a"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("b")) }),
      // 错误传播 · c + (c + 1)
      check("q2_028", fn() { assert eval(Binary(Add, Var("c"), Binary(Add, Var("c"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("c")) }),
      // 整数计算 · (-7 - 3)
      check("q2_029", fn() { assert eval(Binary(Sub, N(-7), N(3)), dict.new()) == Ok(-10) }),
      // 整数计算 · (0 - 4)
      check("q2_030", fn() { assert eval(Binary(Sub, N(0), N(4)), dict.new()) == Ok(-4) }),
      // 整数计算 · (7 - 0)
      check("q2_031", fn() { assert eval(Binary(Sub, N(7), N(0)), dict.new()) == Ok(7) }),
      // 整数计算 · (0 - 0)
      check("q2_032", fn() { assert eval(Binary(Sub, N(0), N(0)), dict.new()) == Ok(0) }),
      // 整数计算 · (2 - -3)
      check("q2_033", fn() { assert eval(Binary(Sub, N(2), N(-3)), dict.new()) == Ok(5) }),
      // 整数计算 · (-12 - -4)
      check("q2_034", fn() { assert eval(Binary(Sub, N(-12), N(-4)), dict.new()) == Ok(-8) }),
      // 整数计算 · (13 - 2)
      check("q2_035", fn() { assert eval(Binary(Sub, N(13), N(2)), dict.new()) == Ok(11) }),
      // 整数计算 · (6 - 6)
      check("q2_036", fn() { assert eval(Binary(Sub, N(6), N(6)), dict.new()) == Ok(0) }),
      // 嵌套 · ((x + 2) - (4 + y))
      check("q2_037", fn() { assert eval(Binary(Sub, Binary(Add, Var("x"), N(2)), Binary(Add, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(2) }),
      // 嵌套 · ((x - 2) - (4 - y))
      check("q2_038", fn() { assert eval(Binary(Sub, Binary(Sub, Var("x"), N(2)), Binary(Sub, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(4) }),
      // 嵌套 · ((x * 2) - (4 * y))
      check("q2_039", fn() { assert eval(Binary(Sub, Binary(Mul, Var("x"), N(2)), Binary(Mul, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(2) }),
      // 嵌套 · ((x / 2) - (4 / y))
      check("q2_040", fn() { assert eval(Binary(Sub, Binary(Div, Var("x"), N(2)), Binary(Div, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(2) }),
      // 错误传播 · x - (a + 1)
      check("q2_041", fn() { assert eval(Binary(Sub, Var("x"), Binary(Add, Var("a"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("a")) }),
      // 错误传播 · z - (y + 1)
      check("q2_042", fn() { assert eval(Binary(Sub, Var("z"), Binary(Add, Var("y"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("z")) }),
      // 错误传播 · b - (a + 1)
      check("q2_043", fn() { assert eval(Binary(Sub, Var("b"), Binary(Add, Var("a"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("b")) }),
      // 错误传播 · c - (c + 1)
      check("q2_044", fn() { assert eval(Binary(Sub, Var("c"), Binary(Add, Var("c"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("c")) }),
      // 整数计算 · (-7 * 3)
      check("q2_045", fn() { assert eval(Binary(Mul, N(-7), N(3)), dict.new()) == Ok(-21) }),
      // 整数计算 · (0 * 4)
      check("q2_046", fn() { assert eval(Binary(Mul, N(0), N(4)), dict.new()) == Ok(0) }),
      // 整数计算 · (7 * 0)
      check("q2_047", fn() { assert eval(Binary(Mul, N(7), N(0)), dict.new()) == Ok(0) }),
      // 整数计算 · (0 * 0)
      check("q2_048", fn() { assert eval(Binary(Mul, N(0), N(0)), dict.new()) == Ok(0) }),
      // 整数计算 · (2 * -3)
      check("q2_049", fn() { assert eval(Binary(Mul, N(2), N(-3)), dict.new()) == Ok(-6) }),
      // 整数计算 · (-12 * -4)
      check("q2_050", fn() { assert eval(Binary(Mul, N(-12), N(-4)), dict.new()) == Ok(48) }),
      // 整数计算 · (13 * 2)
      check("q2_051", fn() { assert eval(Binary(Mul, N(13), N(2)), dict.new()) == Ok(26) }),
      // 整数计算 · (6 * 6)
      check("q2_052", fn() { assert eval(Binary(Mul, N(6), N(6)), dict.new()) == Ok(36) }),
      // 嵌套 · ((x + 2) * (4 + y))
      check("q2_053", fn() { assert eval(Binary(Mul, Binary(Add, Var("x"), N(2)), Binary(Add, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(63) }),
      // 嵌套 · ((x - 2) * (4 - y))
      check("q2_054", fn() { assert eval(Binary(Mul, Binary(Sub, Var("x"), N(2)), Binary(Sub, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(5) }),
      // 嵌套 · ((x * 2) * (4 * y))
      check("q2_055", fn() { assert eval(Binary(Mul, Binary(Mul, Var("x"), N(2)), Binary(Mul, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(168) }),
      // 嵌套 · ((x / 2) * (4 / y))
      check("q2_056", fn() { assert eval(Binary(Mul, Binary(Div, Var("x"), N(2)), Binary(Div, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(3) }),
      // 错误传播 · x * (a + 1)
      check("q2_057", fn() { assert eval(Binary(Mul, Var("x"), Binary(Add, Var("a"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("a")) }),
      // 错误传播 · z * (y + 1)
      check("q2_058", fn() { assert eval(Binary(Mul, Var("z"), Binary(Add, Var("y"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("z")) }),
      // 错误传播 · b * (a + 1)
      check("q2_059", fn() { assert eval(Binary(Mul, Var("b"), Binary(Add, Var("a"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("b")) }),
      // 错误传播 · c * (c + 1)
      check("q2_060", fn() { assert eval(Binary(Mul, Var("c"), Binary(Add, Var("c"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("c")) }),
      // 整数计算 · (-7 / 3)
      check("q2_061", fn() { assert eval(Binary(Div, N(-7), N(3)), dict.new()) == Ok(-2) }),
      // 整数计算 · (0 / 4)
      check("q2_062", fn() { assert eval(Binary(Div, N(0), N(4)), dict.new()) == Ok(0) }),
      // 整数计算 · (7 / 0)
      check("q2_063", fn() { assert eval(Binary(Div, N(7), N(0)), dict.new()) == Ok(0) }),
      // 整数计算 · (0 / 0)
      check("q2_064", fn() { assert eval(Binary(Div, N(0), N(0)), dict.new()) == Ok(0) }),
      // 整数计算 · (2 / -3)
      check("q2_065", fn() { assert eval(Binary(Div, N(2), N(-3)), dict.new()) == Ok(0) }),
      // 整数计算 · (-12 / -4)
      check("q2_066", fn() { assert eval(Binary(Div, N(-12), N(-4)), dict.new()) == Ok(3) }),
      // 整数计算 · (13 / 2)
      check("q2_067", fn() { assert eval(Binary(Div, N(13), N(2)), dict.new()) == Ok(6) }),
      // 整数计算 · (6 / 6)
      check("q2_068", fn() { assert eval(Binary(Div, N(6), N(6)), dict.new()) == Ok(1) }),
      // 嵌套 · ((x + 2) / (4 + y))
      check("q2_069", fn() { assert eval(Binary(Div, Binary(Add, Var("x"), N(2)), Binary(Add, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(1) }),
      // 嵌套 · ((x - 2) / (4 - y))
      check("q2_070", fn() { assert eval(Binary(Div, Binary(Sub, Var("x"), N(2)), Binary(Sub, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(5) }),
      // 嵌套 · ((x * 2) / (4 * y))
      check("q2_071", fn() { assert eval(Binary(Div, Binary(Mul, Var("x"), N(2)), Binary(Mul, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(1) }),
      // 嵌套 · ((x / 2) / (4 / y))
      check("q2_072", fn() { assert eval(Binary(Div, Binary(Div, Var("x"), N(2)), Binary(Div, N(4), Var("y"))), dict.from_list([#("x", 7), #("y", 3)])) == Ok(3) }),
      // 错误传播 · x / (a + 1)
      check("q2_073", fn() { assert eval(Binary(Div, Var("x"), Binary(Add, Var("a"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("a")) }),
      // 错误传播 · z / (y + 1)
      check("q2_074", fn() { assert eval(Binary(Div, Var("z"), Binary(Add, Var("y"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("z")) }),
      // 错误传播 · b / (a + 1)
      check("q2_075", fn() { assert eval(Binary(Div, Var("b"), Binary(Add, Var("a"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("b")) }),
      // 错误传播 · c / (c + 1)
      check("q2_076", fn() { assert eval(Binary(Div, Var("c"), Binary(Add, Var("c"), N(1))), dict.from_list([#("x", 7), #("y", 3)])) == Error(NameNotFound("c")) }),
    ]),
    question("q4", 0, [
      // 按位置绑定 · ["x","y"] · 1 + 2
      check("q4_001", fn() { assert apply(UserFn(["x","y"], Binary(Add, Var("x"), Var("y"))), [1,2]) == Ok(3) }),
      // 按位置绑定 · ["y","x"] · 1 + 2
      check("q4_002", fn() { assert apply(UserFn(["y","x"], Binary(Add, Var("x"), Var("y"))), [1,2]) == Ok(3) }),
      // 按位置绑定 · ["x","y"] · 5 + 0
      check("q4_003", fn() { assert apply(UserFn(["x","y"], Binary(Add, Var("x"), Var("y"))), [5,0]) == Ok(5) }),
      // 按位置绑定 · ["y","x"] · 5 + 0
      check("q4_004", fn() { assert apply(UserFn(["y","x"], Binary(Add, Var("x"), Var("y"))), [5,0]) == Ok(5) }),
      // 按位置绑定 · ["x","y"] · 7 + 3
      check("q4_005", fn() { assert apply(UserFn(["x","y"], Binary(Add, Var("x"), Var("y"))), [7,3]) == Ok(10) }),
      // 按位置绑定 · ["y","x"] · 7 + 3
      check("q4_006", fn() { assert apply(UserFn(["y","x"], Binary(Add, Var("x"), Var("y"))), [7,3]) == Ok(10) }),
      // 按位置绑定 · ["x","y"] · -9 + 4
      check("q4_007", fn() { assert apply(UserFn(["x","y"], Binary(Add, Var("x"), Var("y"))), [-9,4]) == Ok(-5) }),
      // 按位置绑定 · ["y","x"] · -9 + 4
      check("q4_008", fn() { assert apply(UserFn(["y","x"], Binary(Add, Var("x"), Var("y"))), [-9,4]) == Ok(-5) }),
      // 按位置绑定 · ["x","y"] · 2 + -7
      check("q4_009", fn() { assert apply(UserFn(["x","y"], Binary(Add, Var("x"), Var("y"))), [2,-7]) == Ok(-5) }),
      // 按位置绑定 · ["y","x"] · 2 + -7
      check("q4_010", fn() { assert apply(UserFn(["y","x"], Binary(Add, Var("x"), Var("y"))), [2,-7]) == Ok(-5) }),
      // 按位置绑定 · ["x","y"] · 0 + 1
      check("q4_011", fn() { assert apply(UserFn(["x","y"], Binary(Add, Var("x"), Var("y"))), [0,1]) == Ok(1) }),
      // 按位置绑定 · ["y","x"] · 0 + 1
      check("q4_012", fn() { assert apply(UserFn(["y","x"], Binary(Add, Var("x"), Var("y"))), [0,1]) == Ok(1) }),
      // 按位置绑定 · ["x","y"] · 10 + 10
      check("q4_013", fn() { assert apply(UserFn(["x","y"], Binary(Add, Var("x"), Var("y"))), [10,10]) == Ok(20) }),
      // 按位置绑定 · ["y","x"] · 10 + 10
      check("q4_014", fn() { assert apply(UserFn(["y","x"], Binary(Add, Var("x"), Var("y"))), [10,10]) == Ok(20) }),
      // 按位置绑定 · ["x","y"] · 1 - 2
      check("q4_015", fn() { assert apply(UserFn(["x","y"], Binary(Sub, Var("x"), Var("y"))), [1,2]) == Ok(-1) }),
      // 按位置绑定 · ["y","x"] · 1 - 2
      check("q4_016", fn() { assert apply(UserFn(["y","x"], Binary(Sub, Var("x"), Var("y"))), [1,2]) == Ok(1) }),
      // 按位置绑定 · ["x","y"] · 5 - 0
      check("q4_017", fn() { assert apply(UserFn(["x","y"], Binary(Sub, Var("x"), Var("y"))), [5,0]) == Ok(5) }),
      // 按位置绑定 · ["y","x"] · 5 - 0
      check("q4_018", fn() { assert apply(UserFn(["y","x"], Binary(Sub, Var("x"), Var("y"))), [5,0]) == Ok(-5) }),
      // 按位置绑定 · ["x","y"] · 7 - 3
      check("q4_019", fn() { assert apply(UserFn(["x","y"], Binary(Sub, Var("x"), Var("y"))), [7,3]) == Ok(4) }),
      // 按位置绑定 · ["y","x"] · 7 - 3
      check("q4_020", fn() { assert apply(UserFn(["y","x"], Binary(Sub, Var("x"), Var("y"))), [7,3]) == Ok(-4) }),
      // 按位置绑定 · ["x","y"] · -9 - 4
      check("q4_021", fn() { assert apply(UserFn(["x","y"], Binary(Sub, Var("x"), Var("y"))), [-9,4]) == Ok(-13) }),
      // 按位置绑定 · ["y","x"] · -9 - 4
      check("q4_022", fn() { assert apply(UserFn(["y","x"], Binary(Sub, Var("x"), Var("y"))), [-9,4]) == Ok(13) }),
      // 按位置绑定 · ["x","y"] · 2 - -7
      check("q4_023", fn() { assert apply(UserFn(["x","y"], Binary(Sub, Var("x"), Var("y"))), [2,-7]) == Ok(9) }),
      // 按位置绑定 · ["y","x"] · 2 - -7
      check("q4_024", fn() { assert apply(UserFn(["y","x"], Binary(Sub, Var("x"), Var("y"))), [2,-7]) == Ok(-9) }),
      // 按位置绑定 · ["x","y"] · 0 - 1
      check("q4_025", fn() { assert apply(UserFn(["x","y"], Binary(Sub, Var("x"), Var("y"))), [0,1]) == Ok(-1) }),
      // 按位置绑定 · ["y","x"] · 0 - 1
      check("q4_026", fn() { assert apply(UserFn(["y","x"], Binary(Sub, Var("x"), Var("y"))), [0,1]) == Ok(1) }),
      // 按位置绑定 · ["x","y"] · 10 - 10
      check("q4_027", fn() { assert apply(UserFn(["x","y"], Binary(Sub, Var("x"), Var("y"))), [10,10]) == Ok(0) }),
      // 按位置绑定 · ["y","x"] · 10 - 10
      check("q4_028", fn() { assert apply(UserFn(["y","x"], Binary(Sub, Var("x"), Var("y"))), [10,10]) == Ok(0) }),
      // 按位置绑定 · ["x","y"] · 1 * 2
      check("q4_029", fn() { assert apply(UserFn(["x","y"], Binary(Mul, Var("x"), Var("y"))), [1,2]) == Ok(2) }),
      // 按位置绑定 · ["y","x"] · 1 * 2
      check("q4_030", fn() { assert apply(UserFn(["y","x"], Binary(Mul, Var("x"), Var("y"))), [1,2]) == Ok(2) }),
      // 按位置绑定 · ["x","y"] · 5 * 0
      check("q4_031", fn() { assert apply(UserFn(["x","y"], Binary(Mul, Var("x"), Var("y"))), [5,0]) == Ok(0) }),
      // 按位置绑定 · ["y","x"] · 5 * 0
      check("q4_032", fn() { assert apply(UserFn(["y","x"], Binary(Mul, Var("x"), Var("y"))), [5,0]) == Ok(0) }),
      // 按位置绑定 · ["x","y"] · 7 * 3
      check("q4_033", fn() { assert apply(UserFn(["x","y"], Binary(Mul, Var("x"), Var("y"))), [7,3]) == Ok(21) }),
      // 按位置绑定 · ["y","x"] · 7 * 3
      check("q4_034", fn() { assert apply(UserFn(["y","x"], Binary(Mul, Var("x"), Var("y"))), [7,3]) == Ok(21) }),
      // 按位置绑定 · ["x","y"] · -9 * 4
      check("q4_035", fn() { assert apply(UserFn(["x","y"], Binary(Mul, Var("x"), Var("y"))), [-9,4]) == Ok(-36) }),
      // 按位置绑定 · ["y","x"] · -9 * 4
      check("q4_036", fn() { assert apply(UserFn(["y","x"], Binary(Mul, Var("x"), Var("y"))), [-9,4]) == Ok(-36) }),
      // 按位置绑定 · ["x","y"] · 2 * -7
      check("q4_037", fn() { assert apply(UserFn(["x","y"], Binary(Mul, Var("x"), Var("y"))), [2,-7]) == Ok(-14) }),
      // 按位置绑定 · ["y","x"] · 2 * -7
      check("q4_038", fn() { assert apply(UserFn(["y","x"], Binary(Mul, Var("x"), Var("y"))), [2,-7]) == Ok(-14) }),
      // 按位置绑定 · ["x","y"] · 0 * 1
      check("q4_039", fn() { assert apply(UserFn(["x","y"], Binary(Mul, Var("x"), Var("y"))), [0,1]) == Ok(0) }),
      // 按位置绑定 · ["y","x"] · 0 * 1
      check("q4_040", fn() { assert apply(UserFn(["y","x"], Binary(Mul, Var("x"), Var("y"))), [0,1]) == Ok(0) }),
      // 按位置绑定 · ["x","y"] · 10 * 10
      check("q4_041", fn() { assert apply(UserFn(["x","y"], Binary(Mul, Var("x"), Var("y"))), [10,10]) == Ok(100) }),
      // 按位置绑定 · ["y","x"] · 10 * 10
      check("q4_042", fn() { assert apply(UserFn(["y","x"], Binary(Mul, Var("x"), Var("y"))), [10,10]) == Ok(100) }),
      // 按位置绑定 · ["x","y"] · 1 / 2
      check("q4_043", fn() { assert apply(UserFn(["x","y"], Binary(Div, Var("x"), Var("y"))), [1,2]) == Ok(0) }),
      // 按位置绑定 · ["y","x"] · 1 / 2
      check("q4_044", fn() { assert apply(UserFn(["y","x"], Binary(Div, Var("x"), Var("y"))), [1,2]) == Ok(2) }),
      // 按位置绑定 · ["x","y"] · 5 / 0
      check("q4_045", fn() { assert apply(UserFn(["x","y"], Binary(Div, Var("x"), Var("y"))), [5,0]) == Ok(0) }),
      // 按位置绑定 · ["y","x"] · 5 / 0
      check("q4_046", fn() { assert apply(UserFn(["y","x"], Binary(Div, Var("x"), Var("y"))), [5,0]) == Ok(0) }),
      // 按位置绑定 · ["x","y"] · 7 / 3
      check("q4_047", fn() { assert apply(UserFn(["x","y"], Binary(Div, Var("x"), Var("y"))), [7,3]) == Ok(2) }),
      // 按位置绑定 · ["y","x"] · 7 / 3
      check("q4_048", fn() { assert apply(UserFn(["y","x"], Binary(Div, Var("x"), Var("y"))), [7,3]) == Ok(0) }),
      // 按位置绑定 · ["x","y"] · -9 / 4
      check("q4_049", fn() { assert apply(UserFn(["x","y"], Binary(Div, Var("x"), Var("y"))), [-9,4]) == Ok(-2) }),
      // 按位置绑定 · ["y","x"] · -9 / 4
      check("q4_050", fn() { assert apply(UserFn(["y","x"], Binary(Div, Var("x"), Var("y"))), [-9,4]) == Ok(0) }),
      // 按位置绑定 · ["x","y"] · 2 / -7
      check("q4_051", fn() { assert apply(UserFn(["x","y"], Binary(Div, Var("x"), Var("y"))), [2,-7]) == Ok(0) }),
      // 按位置绑定 · ["y","x"] · 2 / -7
      check("q4_052", fn() { assert apply(UserFn(["y","x"], Binary(Div, Var("x"), Var("y"))), [2,-7]) == Ok(-3) }),
      // 按位置绑定 · ["x","y"] · 0 / 1
      check("q4_053", fn() { assert apply(UserFn(["x","y"], Binary(Div, Var("x"), Var("y"))), [0,1]) == Ok(0) }),
      // 按位置绑定 · ["y","x"] · 0 / 1
      check("q4_054", fn() { assert apply(UserFn(["y","x"], Binary(Div, Var("x"), Var("y"))), [0,1]) == Ok(0) }),
      // 按位置绑定 · ["x","y"] · 10 / 10
      check("q4_055", fn() { assert apply(UserFn(["x","y"], Binary(Div, Var("x"), Var("y"))), [10,10]) == Ok(1) }),
      // 按位置绑定 · ["y","x"] · 10 / 10
      check("q4_056", fn() { assert apply(UserFn(["y","x"], Binary(Div, Var("x"), Var("y"))), [10,10]) == Ok(1) }),
      // 实参数量 · 期望 0 实际 0
      check("q4_057", fn() { assert apply(UserFn([], N(42)), []) == Ok(42) }),
      // 实参数量 · 期望 0 实际 1
      check("q4_058", fn() { assert apply(UserFn([], N(42)), [1]) == Error(WrongArgumentCount(0, 1)) }),
      // 实参数量 · 期望 0 实际 2
      check("q4_059", fn() { assert apply(UserFn([], N(42)), [1, 2]) == Error(WrongArgumentCount(0, 2)) }),
      // 实参数量 · 期望 0 实际 3
      check("q4_060", fn() { assert apply(UserFn([], N(42)), [1, 2, 3]) == Error(WrongArgumentCount(0, 3)) }),
      // 实参数量 · 期望 0 实际 4
      check("q4_061", fn() { assert apply(UserFn([], N(42)), [1, 2, 3, 4]) == Error(WrongArgumentCount(0, 4)) }),
      // 实参数量 · 期望 0 实际 5
      check("q4_062", fn() { assert apply(UserFn([], N(42)), [1, 2, 3, 4, 5]) == Error(WrongArgumentCount(0, 5)) }),
      // 直接构造的函数含自由变量 · []
      check("q4_063", fn() { assert apply(UserFn([], Var("t")), []) == Error(NameNotFound("t")) }),
      // 实参数量 · 期望 1 实际 0
      check("q4_064", fn() { assert apply(UserFn(["x"], N(42)), []) == Error(WrongArgumentCount(1, 0)) }),
      // 实参数量 · 期望 1 实际 1
      check("q4_065", fn() { assert apply(UserFn(["x"], N(42)), [1]) == Ok(42) }),
      // 实参数量 · 期望 1 实际 2
      check("q4_066", fn() { assert apply(UserFn(["x"], N(42)), [1, 2]) == Error(WrongArgumentCount(1, 2)) }),
      // 实参数量 · 期望 1 实际 3
      check("q4_067", fn() { assert apply(UserFn(["x"], N(42)), [1, 2, 3]) == Error(WrongArgumentCount(1, 3)) }),
      // 实参数量 · 期望 1 实际 4
      check("q4_068", fn() { assert apply(UserFn(["x"], N(42)), [1, 2, 3, 4]) == Error(WrongArgumentCount(1, 4)) }),
      // 实参数量 · 期望 1 实际 5
      check("q4_069", fn() { assert apply(UserFn(["x"], N(42)), [1, 2, 3, 4, 5]) == Error(WrongArgumentCount(1, 5)) }),
      // 直接构造的函数含自由变量 · ["x"]
      check("q4_070", fn() { assert apply(UserFn(["x"], Var("t")), [0]) == Error(NameNotFound("t")) }),
      // 实参数量 · 期望 2 实际 0
      check("q4_071", fn() { assert apply(UserFn(["y","x"], N(42)), []) == Error(WrongArgumentCount(2, 0)) }),
      // 实参数量 · 期望 2 实际 1
      check("q4_072", fn() { assert apply(UserFn(["y","x"], N(42)), [1]) == Error(WrongArgumentCount(2, 1)) }),
      // 实参数量 · 期望 2 实际 2
      check("q4_073", fn() { assert apply(UserFn(["y","x"], N(42)), [1, 2]) == Ok(42) }),
      // 实参数量 · 期望 2 实际 3
      check("q4_074", fn() { assert apply(UserFn(["y","x"], N(42)), [1, 2, 3]) == Error(WrongArgumentCount(2, 3)) }),
      // 实参数量 · 期望 2 实际 4
      check("q4_075", fn() { assert apply(UserFn(["y","x"], N(42)), [1, 2, 3, 4]) == Error(WrongArgumentCount(2, 4)) }),
      // 实参数量 · 期望 2 实际 5
      check("q4_076", fn() { assert apply(UserFn(["y","x"], N(42)), [1, 2, 3, 4, 5]) == Error(WrongArgumentCount(2, 5)) }),
      // 直接构造的函数含自由变量 · ["y","x"]
      check("q4_077", fn() { assert apply(UserFn(["y","x"], Var("t")), [0, 0]) == Error(NameNotFound("t")) }),
      // 实参数量 · 期望 3 实际 0
      check("q4_078", fn() { assert apply(UserFn(["x","y","z"], N(42)), []) == Error(WrongArgumentCount(3, 0)) }),
      // 实参数量 · 期望 3 实际 1
      check("q4_079", fn() { assert apply(UserFn(["x","y","z"], N(42)), [1]) == Error(WrongArgumentCount(3, 1)) }),
      // 实参数量 · 期望 3 实际 2
      check("q4_080", fn() { assert apply(UserFn(["x","y","z"], N(42)), [1, 2]) == Error(WrongArgumentCount(3, 2)) }),
      // 实参数量 · 期望 3 实际 3
      check("q4_081", fn() { assert apply(UserFn(["x","y","z"], N(42)), [1, 2, 3]) == Ok(42) }),
      // 实参数量 · 期望 3 实际 4
      check("q4_082", fn() { assert apply(UserFn(["x","y","z"], N(42)), [1, 2, 3, 4]) == Error(WrongArgumentCount(3, 4)) }),
      // 实参数量 · 期望 3 实际 5
      check("q4_083", fn() { assert apply(UserFn(["x","y","z"], N(42)), [1, 2, 3, 4, 5]) == Error(WrongArgumentCount(3, 5)) }),
      // 直接构造的函数含自由变量 · ["x","y","z"]
      check("q4_084", fn() { assert apply(UserFn(["x","y","z"], Var("t")), [0, 0, 0]) == Error(NameNotFound("t")) }),
      // 实参数量 · 期望 4 实际 0
      check("q4_085", fn() { assert apply(UserFn(["a","b","c","d"], N(42)), []) == Error(WrongArgumentCount(4, 0)) }),
      // 实参数量 · 期望 4 实际 1
      check("q4_086", fn() { assert apply(UserFn(["a","b","c","d"], N(42)), [1]) == Error(WrongArgumentCount(4, 1)) }),
      // 实参数量 · 期望 4 实际 2
      check("q4_087", fn() { assert apply(UserFn(["a","b","c","d"], N(42)), [1, 2]) == Error(WrongArgumentCount(4, 2)) }),
      // 实参数量 · 期望 4 实际 3
      check("q4_088", fn() { assert apply(UserFn(["a","b","c","d"], N(42)), [1, 2, 3]) == Error(WrongArgumentCount(4, 3)) }),
      // 实参数量 · 期望 4 实际 4
      check("q4_089", fn() { assert apply(UserFn(["a","b","c","d"], N(42)), [1, 2, 3, 4]) == Ok(42) }),
      // 实参数量 · 期望 4 实际 5
      check("q4_090", fn() { assert apply(UserFn(["a","b","c","d"], N(42)), [1, 2, 3, 4, 5]) == Error(WrongArgumentCount(4, 5)) }),
      // 直接构造的函数含自由变量 · ["a","b","c","d"]
      check("q4_091", fn() { assert apply(UserFn(["a","b","c","d"], Var("t")), [0, 0, 0, 0]) == Error(NameNotFound("t")) }),
    ]),
    question("q3", 0, [
      // 重复形参 · []
      check("q3_001", fn() { assert distinct(find_duplicates([])) == [] }),
      // 重复形参 · ["a"]
      check("q3_002", fn() { assert distinct(find_duplicates(["a"])) == [] }),
      // 重复形参 · ["x","y"]
      check("q3_003", fn() { assert distinct(find_duplicates(["x","y"])) == [] }),
      // 重复形参 · ["y","x"]
      check("q3_004", fn() { assert distinct(find_duplicates(["y","x"])) == [] }),
      // 重复形参 · ["x","y","z"]
      check("q3_005", fn() { assert distinct(find_duplicates(["x","y","z"])) == [] }),
      // 重复形参 · ["x","y","x"]
      check("q3_006", fn() { assert distinct(find_duplicates(["x","y","x"])) == ["x"] }),
      // 重复形参 · ["x","x","x"]
      check("q3_007", fn() { assert distinct(find_duplicates(["x","x","x"])) == ["x"] }),
      // 重复形参 · ["a","b","a"]
      check("q3_008", fn() { assert distinct(find_duplicates(["a","b","a"])) == ["a"] }),
      // 重复形参 · ["a","b","b","a"]
      check("q3_009", fn() { assert distinct(find_duplicates(["a","b","b","a"])) == ["a","b"] }),
      // 重复形参 · ["x","y","y","z","z","y"]
      check("q3_010", fn() { assert distinct(find_duplicates(["x","y","y","z","z","y"])) == ["y","z"] }),
      // 重复形参 · ["z","y","x","x","y","z"]
      check("q3_011", fn() { assert distinct(find_duplicates(["z","y","x","x","y","z"])) == ["x","y","z"] }),
      // 重复形参 · ["a","b","c","d","a","b","a"]
      check("q3_012", fn() { assert distinct(find_duplicates(["a","b","c","d","a","b","a"])) == ["a","b"] }),
      // 重复形参 · ["a","a","a","a","b","b","b","b","c","c"]
      check("q3_013", fn() { assert distinct(find_duplicates(["a","a","a","a","b","b","b","b","c","c"])) == ["a","b","c"] }),
      // 重复形参 · ["z","z","y","y","x","x"]
      check("q3_014", fn() { assert distinct(find_duplicates(["z","z","y","y","x","x"])) == ["x","y","z"] }),
      // 未绑定变量 · [] · 常量
      check("q3_015", fn() { assert distinct(find_unbound(N(7), [])) == [] }),
      // 构造与错误优先级 · [] · 常量
      check("q3_016", fn() { assert make_fn([], N(7)) == Ok(UserFn([], N(7))) }),
      // 未绑定变量 · [] · x
      check("q3_017", fn() { assert distinct(find_unbound(Var("x"), [])) == ["x"] }),
      // 构造与错误优先级 · [] · x
      check("q3_018", fn() { let assert Error(VariablesNotBound(got)) = make_fn([], Var("x"))
        assert list.sort(got, string.compare) == ["x"] }),
      // 未绑定变量 · [] · xy
      check("q3_019", fn() { assert distinct(find_unbound(Binary(Sub, Var("x"), Var("y")), [])) == ["x","y"] }),
      // 构造与错误优先级 · [] · xy
      check("q3_020", fn() { let assert Error(VariablesNotBound(got)) = make_fn([], Binary(Sub, Var("x"), Var("y")))
        assert list.sort(got, string.compare) == ["x","y"] }),
      // 未绑定变量 · [] · xz
      check("q3_021", fn() { assert distinct(find_unbound(Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))), [])) == ["x","z"] }),
      // 构造与错误优先级 · [] · xz
      check("q3_022", fn() { let assert Error(VariablesNotBound(got)) = make_fn([], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["x","z"] }),
      // 未绑定变量 · ["x"] · 常量
      check("q3_023", fn() { assert distinct(find_unbound(N(7), ["x"])) == [] }),
      // 构造与错误优先级 · ["x"] · 常量
      check("q3_024", fn() { assert make_fn(["x"], N(7)) == Ok(UserFn(["x"], N(7))) }),
      // 未绑定变量 · ["x"] · x
      check("q3_025", fn() { assert distinct(find_unbound(Var("x"), ["x"])) == [] }),
      // 构造与错误优先级 · ["x"] · x
      check("q3_026", fn() { assert make_fn(["x"], Var("x")) == Ok(UserFn(["x"], Var("x"))) }),
      // 未绑定变量 · ["x"] · xy
      check("q3_027", fn() { assert distinct(find_unbound(Binary(Sub, Var("x"), Var("y")), ["x"])) == ["y"] }),
      // 构造与错误优先级 · ["x"] · xy
      check("q3_028", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["x"], Binary(Sub, Var("x"), Var("y")))
        assert list.sort(got, string.compare) == ["y"] }),
      // 未绑定变量 · ["x"] · xz
      check("q3_029", fn() { assert distinct(find_unbound(Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))), ["x"])) == ["z"] }),
      // 构造与错误优先级 · ["x"] · xz
      check("q3_030", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["x"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["z"] }),
      // 未绑定变量 · ["y"] · 常量
      check("q3_031", fn() { assert distinct(find_unbound(N(7), ["y"])) == [] }),
      // 构造与错误优先级 · ["y"] · 常量
      check("q3_032", fn() { assert make_fn(["y"], N(7)) == Ok(UserFn(["y"], N(7))) }),
      // 未绑定变量 · ["y"] · x
      check("q3_033", fn() { assert distinct(find_unbound(Var("x"), ["y"])) == ["x"] }),
      // 构造与错误优先级 · ["y"] · x
      check("q3_034", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["y"], Var("x"))
        assert list.sort(got, string.compare) == ["x"] }),
      // 未绑定变量 · ["y"] · xy
      check("q3_035", fn() { assert distinct(find_unbound(Binary(Sub, Var("x"), Var("y")), ["y"])) == ["x"] }),
      // 构造与错误优先级 · ["y"] · xy
      check("q3_036", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["y"], Binary(Sub, Var("x"), Var("y")))
        assert list.sort(got, string.compare) == ["x"] }),
      // 未绑定变量 · ["y"] · xz
      check("q3_037", fn() { assert distinct(find_unbound(Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))), ["y"])) == ["x","z"] }),
      // 构造与错误优先级 · ["y"] · xz
      check("q3_038", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["y"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["x","z"] }),
      // 未绑定变量 · ["z"] · 常量
      check("q3_039", fn() { assert distinct(find_unbound(N(7), ["z"])) == [] }),
      // 构造与错误优先级 · ["z"] · 常量
      check("q3_040", fn() { assert make_fn(["z"], N(7)) == Ok(UserFn(["z"], N(7))) }),
      // 未绑定变量 · ["z"] · x
      check("q3_041", fn() { assert distinct(find_unbound(Var("x"), ["z"])) == ["x"] }),
      // 构造与错误优先级 · ["z"] · x
      check("q3_042", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["z"], Var("x"))
        assert list.sort(got, string.compare) == ["x"] }),
      // 未绑定变量 · ["z"] · xy
      check("q3_043", fn() { assert distinct(find_unbound(Binary(Sub, Var("x"), Var("y")), ["z"])) == ["x","y"] }),
      // 构造与错误优先级 · ["z"] · xy
      check("q3_044", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["z"], Binary(Sub, Var("x"), Var("y")))
        assert list.sort(got, string.compare) == ["x","y"] }),
      // 未绑定变量 · ["z"] · xz
      check("q3_045", fn() { assert distinct(find_unbound(Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))), ["z"])) == ["x"] }),
      // 构造与错误优先级 · ["z"] · xz
      check("q3_046", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["z"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["x"] }),
      // 未绑定变量 · ["x","y"] · 常量
      check("q3_047", fn() { assert distinct(find_unbound(N(7), ["x","y"])) == [] }),
      // 构造与错误优先级 · ["x","y"] · 常量
      check("q3_048", fn() { assert make_fn(["x","y"], N(7)) == Ok(UserFn(["x","y"], N(7))) }),
      // 未绑定变量 · ["x","y"] · x
      check("q3_049", fn() { assert distinct(find_unbound(Var("x"), ["x","y"])) == [] }),
      // 构造与错误优先级 · ["x","y"] · x
      check("q3_050", fn() { assert make_fn(["x","y"], Var("x")) == Ok(UserFn(["x","y"], Var("x"))) }),
      // 未绑定变量 · ["x","y"] · xy
      check("q3_051", fn() { assert distinct(find_unbound(Binary(Sub, Var("x"), Var("y")), ["x","y"])) == [] }),
      // 构造与错误优先级 · ["x","y"] · xy
      check("q3_052", fn() { assert make_fn(["x","y"], Binary(Sub, Var("x"), Var("y"))) == Ok(UserFn(["x","y"], Binary(Sub, Var("x"), Var("y")))) }),
      // 未绑定变量 · ["x","y"] · xz
      check("q3_053", fn() { assert distinct(find_unbound(Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))), ["x","y"])) == ["z"] }),
      // 构造与错误优先级 · ["x","y"] · xz
      check("q3_054", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["x","y"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["z"] }),
      // 未绑定变量 · ["y","x"] · 常量
      check("q3_055", fn() { assert distinct(find_unbound(N(7), ["y","x"])) == [] }),
      // 构造与错误优先级 · ["y","x"] · 常量
      check("q3_056", fn() { assert make_fn(["y","x"], N(7)) == Ok(UserFn(["y","x"], N(7))) }),
      // 未绑定变量 · ["y","x"] · x
      check("q3_057", fn() { assert distinct(find_unbound(Var("x"), ["y","x"])) == [] }),
      // 构造与错误优先级 · ["y","x"] · x
      check("q3_058", fn() { assert make_fn(["y","x"], Var("x")) == Ok(UserFn(["y","x"], Var("x"))) }),
      // 未绑定变量 · ["y","x"] · xy
      check("q3_059", fn() { assert distinct(find_unbound(Binary(Sub, Var("x"), Var("y")), ["y","x"])) == [] }),
      // 构造与错误优先级 · ["y","x"] · xy
      check("q3_060", fn() { assert make_fn(["y","x"], Binary(Sub, Var("x"), Var("y"))) == Ok(UserFn(["y","x"], Binary(Sub, Var("x"), Var("y")))) }),
      // 未绑定变量 · ["y","x"] · xz
      check("q3_061", fn() { assert distinct(find_unbound(Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))), ["y","x"])) == ["z"] }),
      // 构造与错误优先级 · ["y","x"] · xz
      check("q3_062", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["y","x"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["z"] }),
      // 未绑定变量 · ["y","z"] · 常量
      check("q3_063", fn() { assert distinct(find_unbound(N(7), ["y","z"])) == [] }),
      // 构造与错误优先级 · ["y","z"] · 常量
      check("q3_064", fn() { assert make_fn(["y","z"], N(7)) == Ok(UserFn(["y","z"], N(7))) }),
      // 未绑定变量 · ["y","z"] · x
      check("q3_065", fn() { assert distinct(find_unbound(Var("x"), ["y","z"])) == ["x"] }),
      // 构造与错误优先级 · ["y","z"] · x
      check("q3_066", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["y","z"], Var("x"))
        assert list.sort(got, string.compare) == ["x"] }),
      // 未绑定变量 · ["y","z"] · xy
      check("q3_067", fn() { assert distinct(find_unbound(Binary(Sub, Var("x"), Var("y")), ["y","z"])) == ["x"] }),
      // 构造与错误优先级 · ["y","z"] · xy
      check("q3_068", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["y","z"], Binary(Sub, Var("x"), Var("y")))
        assert list.sort(got, string.compare) == ["x"] }),
      // 未绑定变量 · ["y","z"] · xz
      check("q3_069", fn() { assert distinct(find_unbound(Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))), ["y","z"])) == ["x"] }),
      // 构造与错误优先级 · ["y","z"] · xz
      check("q3_070", fn() { let assert Error(VariablesNotBound(got)) = make_fn(["y","z"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["x"] }),
      // 未绑定变量 · ["x","y","z"] · 常量
      check("q3_071", fn() { assert distinct(find_unbound(N(7), ["x","y","z"])) == [] }),
      // 构造与错误优先级 · ["x","y","z"] · 常量
      check("q3_072", fn() { assert make_fn(["x","y","z"], N(7)) == Ok(UserFn(["x","y","z"], N(7))) }),
      // 未绑定变量 · ["x","y","z"] · x
      check("q3_073", fn() { assert distinct(find_unbound(Var("x"), ["x","y","z"])) == [] }),
      // 构造与错误优先级 · ["x","y","z"] · x
      check("q3_074", fn() { assert make_fn(["x","y","z"], Var("x")) == Ok(UserFn(["x","y","z"], Var("x"))) }),
      // 未绑定变量 · ["x","y","z"] · xy
      check("q3_075", fn() { assert distinct(find_unbound(Binary(Sub, Var("x"), Var("y")), ["x","y","z"])) == [] }),
      // 构造与错误优先级 · ["x","y","z"] · xy
      check("q3_076", fn() { assert make_fn(["x","y","z"], Binary(Sub, Var("x"), Var("y"))) == Ok(UserFn(["x","y","z"], Binary(Sub, Var("x"), Var("y")))) }),
      // 未绑定变量 · ["x","y","z"] · xz
      check("q3_077", fn() { assert distinct(find_unbound(Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))), ["x","y","z"])) == [] }),
      // 构造与错误优先级 · ["x","y","z"] · xz
      check("q3_078", fn() { assert make_fn(["x","y","z"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z")))) == Ok(UserFn(["x","y","z"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))) }),
      // 构造与错误优先级 · ["x","x"] · 常量
      check("q3_079", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["x","x"], N(7))
        assert list.sort(got, string.compare) == ["x"] }),
      // 构造与错误优先级 · ["x","x"] · x
      check("q3_080", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["x","x"], Var("x"))
        assert list.sort(got, string.compare) == ["x"] }),
      // 构造与错误优先级 · ["x","x"] · xy
      check("q3_081", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["x","x"], Binary(Sub, Var("x"), Var("y")))
        assert list.sort(got, string.compare) == ["x"] }),
      // 构造与错误优先级 · ["x","x"] · xz
      check("q3_082", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["x","x"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["x"] }),
      // 构造与错误优先级 · ["x","x","y"] · 常量
      check("q3_083", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["x","x","y"], N(7))
        assert list.sort(got, string.compare) == ["x"] }),
      // 构造与错误优先级 · ["x","x","y"] · x
      check("q3_084", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["x","x","y"], Var("x"))
        assert list.sort(got, string.compare) == ["x"] }),
      // 构造与错误优先级 · ["x","x","y"] · xy
      check("q3_085", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["x","x","y"], Binary(Sub, Var("x"), Var("y")))
        assert list.sort(got, string.compare) == ["x"] }),
      // 构造与错误优先级 · ["x","x","y"] · xz
      check("q3_086", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["x","x","y"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["x"] }),
      // 构造与错误优先级 · ["z","y","z","y"] · 常量
      check("q3_087", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["z","y","z","y"], N(7))
        assert list.sort(got, string.compare) == ["y","z"] }),
      // 构造与错误优先级 · ["z","y","z","y"] · x
      check("q3_088", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["z","y","z","y"], Var("x"))
        assert list.sort(got, string.compare) == ["y","z"] }),
      // 构造与错误优先级 · ["z","y","z","y"] · xy
      check("q3_089", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["z","y","z","y"], Binary(Sub, Var("x"), Var("y")))
        assert list.sort(got, string.compare) == ["y","z"] }),
      // 构造与错误优先级 · ["z","y","z","y"] · xz
      check("q3_090", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["z","y","z","y"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["y","z"] }),
      // 构造与错误优先级 · ["a","a","b","b","b"] · 常量
      check("q3_091", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["a","a","b","b","b"], N(7))
        assert list.sort(got, string.compare) == ["a","b"] }),
      // 构造与错误优先级 · ["a","a","b","b","b"] · x
      check("q3_092", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["a","a","b","b","b"], Var("x"))
        assert list.sort(got, string.compare) == ["a","b"] }),
      // 构造与错误优先级 · ["a","a","b","b","b"] · xy
      check("q3_093", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["a","a","b","b","b"], Binary(Sub, Var("x"), Var("y")))
        assert list.sort(got, string.compare) == ["a","b"] }),
      // 构造与错误优先级 · ["a","a","b","b","b"] · xz
      check("q3_094", fn() { let assert Error(DuplicateParameterNames(got)) = make_fn(["a","a","b","b","b"], Binary(Add, Var("z"), Binary(Mul, Var("x"), Var("z"))))
        assert list.sort(got, string.compare) == ["a","b"] }),
    ]),
  ])
}
