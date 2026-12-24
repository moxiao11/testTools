"""把表驱动的公开用例注册成独立的 pytest 测试，同时供发布脚本读取名称。"""
from importlib import import_module


def register(namespace, module):
    entries = namespace['CASES'] = {}
    # 生成清单时不加载学生的作业。实际测评时在 pytest 收集阶段检查导入错误。
    target = None if namespace['__name__'] == 'manifest' else import_module(module)

    def add(question, label, check, *args):
        tests = entries.setdefault(f'q{question}', {})
        name = f'test_q{question}_{len(tests)+1:03d}'
        if label in tests.values():
            raise ValueError(f'重复用例：{question} / {label}')
        tests[name] = label

        def example():
            check(target, *args)
        example.__name__ = name
        example.__doc__ = label
        namespace[name] = example
    return add
