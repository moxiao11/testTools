"""Generate the Fall 2026 lab manifest from the original labNN.zip files."""
import hashlib
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

# Preserve the lab's numbering. ? uses the course's interactive WWPD session,
# * marks optional questions and - means there is no local programming test.
LABS = [
    ('环境配置与第一次测试', ['猜猜输出? python_basics', '凑出2026 twenty_twenty_six']),
    ('函数与控制流', ['返回值与打印? return_and_print', '条件分支? if_statements', '取一位数字 pick_digit',
                  '中间的数 middle', '下降阶乘 falling', '找出倍数 divisible_by_k', '相邻的两个8 double_eights',
                  '-', '数位求和* sum_digits']),
    ('高阶函数', ['短路求值? short_circuit', '函数的返回值? hof_wwpd', '匿名函数? lambda_wwpd',
                 '分段函数 piecewise', '按条件计数 count_cond', '-', '-', '循环调用* cycle']),
    ('列表与递归', ['列表和范围? lists_wwpd', '按条件打印 print_if', '离下标有多远 close',
                  '列表推导式? list_comprehensions_wwpd', '完全平方数 squares', '相邻的两个8 double_eights',
                  '展开嵌套列表 flatten', '配成十* count_digit ten_pairs', '层层调用* make_onion']),
    ('链表', ['读懂链表? link_wwpd', '替换元素 change', '去掉一项 without', '隔项打印 print_every_other',
              '用链表存数字 store_digits', '凑出总和* linked_sum', '最大配对和* max_pair_sum']),
    ('树', ['给叶子添分支 sprout_leaves', '路径和 pathsum', '剪掉叶子 prune_leaves', '平衡树* sum_tree balanced']),
    ('可变数据与类', ['列表的变化? list_mutation_wwpd', '原地插入 insert_items', '按键分组 group_by',
                     '造币厂 Mint', '自动售货机 VendingMachine']),
    ('迭代器与生成器', ['迭代器的状态? iterators_wwpd', '统计出现次数 count_occurrences', '连续重复 repeated',
                        '无限冰雹序列 hailstone', '合并有序序列 merge', '拆成平方数* squares', '共享引用*? mutation_wwpd']),
    ('Gleam 列表', ['恰好凑齐 perfect_fit', '移除元素 remove', '两两分组 pair_up', '递增分段* up']),
    ('Web 应用 · 石头剪刀布', ['更新对局 update', '出拳按钮 view_buttons', '回看历史* history', '从这里继续* continue', '-']),
    ('SQL 查询', ['早开门的披萨店 opening', '能学多久 study', '最新的电影 newest', '超长电影 long_movies']),
    ('SQL 聚合', ['带狗的电影 dog_movies', '常演主角的演员 leads', '按年代统计长片 long_movies', '考场座位总数 seats',
                 '共用考场 shared', '秘密消息 decoded_once', '再解一次 decoded_twice']),
]


def digest(value):
    return hashlib.sha256(value).hexdigest()


def build(source):
    catalog = {}
    for i, (title, rows) in enumerate(LABS):
        lab = f'lab{i:02}'
        archive = source / (lab + '.zip')
        lang = 'Python' if i < 8 else 'Gleam' if i < 10 else 'SQL'
        groups = {}
        with ZipFile(archive) as z:
            conf = json.loads(z.read(lab + '/grader.json'))
            assert conf['assignment'] == lab and conf['offering'] == '61a-fa26'
            if lang == 'Gleam':
                grader = z.read(f'{lab}/test/{lab}_test.gleam').decode()
                gleam = {key: re.findall(r'check\(\s*"(\w+)"', body)
                         for key, body in re.findall(r'question\("(\w+)", 0, \[(.*?)\]\)', grader, re.S)}
            for num, row in enumerate(rows, 1):
                if row == '-':
                    continue
                label, *selectors = row.split()
                tests = []
                for name in selectors:
                    if lang == 'Gleam':
                        tests.extend(gleam[name])
                    elif lang == 'SQL' or '?' in label:
                        assert f'{lab}/tests/{name}.py' in z.namelist()
                        tests.append(f'tests/{name}.py::tests.{name}.{name}')
                    else:
                        tests.append(f'{lab}.py::{lab}.{name}')
                        syntax = name + '_syntax_check'
                        if f'{lab}/tests/{syntax}.py' in z.namelist():
                            tests.append(f'tests/{syntax}.py::tests.{syntax}.{syntax}')
                assert tests and len(set(tests)) == len(tests)
                groups[f'q{num}'] = dict(title=label.rstrip('*?'), optional='*' in label, interactive='?' in label,
                                          selectors=selectors, tests=tests)
        checksum = digest(archive.read_bytes())
        version = digest(json.dumps([groups, checksum]).encode())[:12]
        catalog['cs61a-'+lab] = dict(title=title, lang=lang, zip=checksum, course=groups,
                                     courseVersion=f'cs61a-fa26-{lab}-course-{version}')
    from extended import attach
    for key, entry in catalog.items():
        attach(key[6:], entry)
    return catalog


if __name__ == '__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(build(Path(sys.argv[1])), ensure_ascii=False, indent=2)+'\n')
