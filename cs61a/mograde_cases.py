"""Register each case as a pytest test and expose its label to the manifest builder."""
from importlib import import_module


def register(namespace, module):
    entries = namespace['CASES'] = {}
    # Only import student code during pytest collection, never when building the manifest.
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
