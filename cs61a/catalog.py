"""Generate the client and Worker manifest from the pinned Berkeley starter archives."""
from pathlib import Path
import hashlib
import json
import re
import runpy
from zipfile import ZipFile
from generate_gleam import GENERATORS

HERE = Path(__file__).resolve().parent
# Each row keeps the official question number. A dash is a non-programming survey.
SPEC = [
    ('函数', ['加上绝对值 a_plus_abs_b', '三个数选两个 two_of_three', '最大真因数 largest_factor', '冰雹序列 hailstone']),
    ('高阶函数', ['连乘 product', '累积 accumulate summation_using_accumulate product_using_accumulate', '重复调用 make_repeater', '复合顺序 composite_identity', '丘奇数* church_to_int add_church mul_church pow_church']),
    ('递归', ['数一数有几个8 num_eights', '数位距离 digit_distance', '交错求和 interleaved_sum', '硬币找零 count_coins', '最大子序列 max_subseq', '汉诺塔* move_stack', '匿名阶乘* make_anonymous_factorial']),
    ('递归数据', ['行星吊饰 total_mass balanced', '交织链表 interleave', '背包问题 knapsack', '寻找浆果 berry_finder', '最大路径和 max_path_sum']),
    ('列表的原地修改', ['深层映射 deep_map', '所有奇数和 all_odd_sums', '逐位加法 adder']),
    ('类与对象', ['-', '免费提现 Account FreeChecking', '黄瓜纸牌 Cucumber', '猫* Cat.__init__ Cat.talk Cat.get_hungry Cat.eat']),
    ('Gleam 编程', ['快速乘方 pow', '最小因数 smallest_factor', '寻找最小值 min sqrt', '两两成对 pairs', '最长严格递增子序列 longest_increasing']),
    ('解释器', ['表达式转字符串 to_string', '表达式求值 eval', '构造函数 make_fn', '应用函数 apply']),
    ('SQL 查询', ['按亲代身高排序 by_parent_height', '狗的体型 size_of_dogs', '同胞描述句 sentences', '身高波动范围 low_variance'])
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def extra(hw, lang, groups):
    if lang=='Gleam':
        file = HERE / f'extra_{hw}.gleam'
        files = {'test/mograde_extra.gleam': sha(file.read_bytes())}
        source, cases = GENERATORS[hw]()
        assert file.read_text(encoding='utf-8') == source, 'Run generate_gleam.py first.'
    else:
        file = HERE / f'extra_{hw}.py'
        files = {name:sha((HERE/name).read_bytes()) for name in (file.name,'mograde_cases.py')}
        entries = runpy.run_path(str(file),run_name='manifest')['CASES']
        cases = {q:{file.name+'::'+name:label for name,label in tests.items()} for q,tests in entries.items()}
    assert cases.keys()==groups.keys()
    result = {}
    for q, group in groups.items():
        tests = cases[q]
        assert tests and len(set(tests.values()))==len(tests)
        result[q] = dict(title=group['title'],optional=group['optional'], selectors=[q] if lang=='Gleam' else [],
                         tests=list(tests),labels=list(tests.values()))
    return result,files


# Only these exact comment-only revisions keep the original scoring IDs.
# The CLI still validates current file bytes. Future edits generate new IDs.
COMMENT_ONLY_REVISIONS = {
    "cs61a-fa26-hw01-extra-50e1f0338eae": "cs61a-fa26-hw01-extra-900cdb59e88a",
    "cs61a-fa26-hw02-extra-cbe761337cbd": "cs61a-fa26-hw02-extra-2a967e39bb99",
    "cs61a-fa26-hw03-extra-28ab9cf359c9": "cs61a-fa26-hw03-extra-13a22338e385",
    "cs61a-fa26-hw04-extra-cb00e3420a1b": "cs61a-fa26-hw04-extra-85485109c407",
    "cs61a-fa26-hw05-extra-bf0ca3e25e2f": "cs61a-fa26-hw05-extra-7d49d7554540",
    "cs61a-fa26-hw06-extra-877428dbf7eb": "cs61a-fa26-hw06-extra-98a08d6040e7",
    "cs61a-fa26-hw07-extra-1ec8ea9f6ea8": "cs61a-fa26-hw07-extra-03c37b227fac",
    "cs61a-fa26-hw08-extra-47cbb39abc95": "cs61a-fa26-hw08-extra-0687dc817a83",
    "cs61a-fa26-hw09-extra-267aa803cead": "cs61a-fa26-hw09-extra-2cb7916ef844"
}


def build(folder):
    catalog = {}
    for i, (title, questions) in enumerate(SPEC, 1):
        hw = f'hw{i:02}'
        path = folder / (hw + '.zip')
        lang = 'Gleam' if i in (7, 8) else 'SQL' if i == 9 else 'Python'
        with ZipFile(path) as archive:
            assert json.loads(archive.read(hw+'/grader.json'))['offering'] == '61a-fa26'
            groups = {}
            if lang == 'Gleam':
                grader = archive.read(f'{hw}/test/{hw}_test.gleam').decode()
                gleam = {key: re.findall(r'check\(\s*"(\w+)"', body)
                         for key, body in re.findall(r'question\("(\w+)", 0, \[(.*?)\]\)', grader, re.S)}
            for j, question in enumerate(questions, 1):
                if question == '-':
                    continue
                label, *selectors = question.split()
                tests = []
                for name in selectors:
                    if lang == 'Gleam':
                        tests.extend(gleam[name])
                    elif lang == 'SQL':
                        tests.append(f'tests/{name}.py::tests.{name}.{name}')
                    else:
                        tests.append(f'{hw}.py::{hw}.{name}')
                        if i == 1 and j <= 2:
                            stem = name + '_syntax_check'
                            tests.append(f'tests/{stem}.py::tests.{stem}.{stem}')
                assert tests
                groups['q'+str(j)] = dict(title=label.rstrip('*'), optional=label.endswith('*'), tests=tests, selectors=selectors)
            entry = dict(title=title, lang=lang, zip=sha(path.read_bytes()), course=groups)
            entry['extra'], entry['extraFiles'] = extra(hw, lang, groups)
            for track in ['course','extra']:
                if track in entry:
                    identity = entry[track], entry['extraFiles'] if track == 'extra' else entry['zip']
                    entry[track+'Version'] = f'cs61a-fa26-{hw}-{track}-'+sha(json.dumps(identity).encode())[:12]
            version = entry['extraVersion']
            entry['extraVersion'] = COMMENT_ONLY_REVISIONS.get(version, version)
            catalog['cs61a-'+hw] = entry
    return catalog


if __name__ == '__main__':
    import sys
    (HERE/'catalog.json').write_text(json.dumps(build(Path(sys.argv[1])), ensure_ascii=False, indent=2)+'\n')
