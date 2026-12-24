"""Check the result and the expression rules independently."""
import ast
import inspect
from contextlib import redirect_stdout
from io import StringIO
from mograde_cases import register

case = register(globals(), 'lab00')


def value(m):
    assert m.twenty_twenty_six() == 2026


def output(m):
    log = StringIO()
    with redirect_stdout(log):
        m.twenty_twenty_six()
    assert not log.getvalue()


def expression(m):
    tree = ast.parse(inspect.getsource(m.twenty_twenty_six))
    ret, = [n.value for n in ast.walk(tree) if isinstance(n, ast.Return)]
    assert isinstance(ret, ast.BinOp)
    for node in ast.walk(ret):
        assert isinstance(node, (ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Mult,
                                 ast.Sub, ast.Pow, ast.Mod, ast.USub, ast.UAdd))
        if isinstance(node, ast.Constant):
            assert type(node.value) in (int, float)


case(2, '返回 2026', value)
case(2, '没有多余的打印', output)
case(2, '用题目允许的数字和运算符构造表达式', expression)
