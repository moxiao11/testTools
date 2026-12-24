"""Index the public project tests. Keep original project archives outside the repository."""
import ast
import hashlib
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ANIMATOR = ['变量求值', '调用表达式', '列表字面量', '局部绑定', '分支匹配', '列表模式',
            '调用自定义函数', '匿名函数', '画布标识', '控制面板标识', '绘图列表标识', '扩展说明']
PROJECTS = {
    'hog': ('P1', 'Hog', 'Python', ['熟悉骰子', '掷骰子', '零骰规则', '一个回合', '更新分数',
            '模拟对局', '固定策略', '判断固定策略', '多次取平均', '实验比较', '零骰策略', '综合策略', '自选策略']),
    'cats': ('P2', 'Cats', 'Python', ['选择段落', '匹配主题', '准确率', '打字速度', '自动纠错', '替换距离',
             '编辑距离', '报告进度', '逐词用时', '最快输入', '缓存距离']),
    'ants': ('P3', 'Ants', 'Python', ['资源与消耗', '连接位置', '搜索目标', '射程', '火蚁', '墙蚁',
              '饥饿蚁', '容器', '放置规则', '保护蚁', '坦克蚁', '水域', '潜水蚁', '蚁后',
              '减速', '惊吓', '忍者', '激光']),
    'animator': ('P4', 'Animator', 'Gleam', ANIMATOR),
    'animator-ts': ('P4 TS', 'Animator · TypeScript', 'Gleam', ANIMATOR),
    'hog_contest': ('Hog', 'Hog Strategy Contest', 'Python', ['策略格式检查']),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def python_tests(archive, slug):
    files = sorted(n for n in archive.namelist() if re.fullmatch(slug + r'/tests/(?:q\w+|validate)\.py', n))
    for name in files:
        section = Path(name).stem
        question = 'q1' if section == 'validate' else re.sub('^q0(?=[0-9])', 'q', section.lower())
        functions = [fn for fn in ast.parse(archive.read(name)).body if isinstance(fn, ast.FunctionDef)
                     and any(isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == 'points'
                             for d in fn.decorator_list)]
        tests = [f'tests/{section}.py::tests.{section}.{fn.name}' for fn in functions]
        interactive = any('LOCKED:' in (ast.get_docstring(fn) or '') for fn in functions)
        yield question, section, tests, interactive


def animator_tests(archive, slug):
    # Q13 and Q14 require deployment or video links. Never trigger those checks.
    for file in ['interpreter_questions', slug.replace('-', '_') + '_test']:
        text = archive.read(f'{slug}/test/{file}.gleam').decode()
        for q, body in re.findall(r'question\("(q\d+)", \d+, \[(.*?)\]\)', text, re.S):
            if int(q[1:]) <= 12:
                yield q, q, re.findall(r'(?:untimed_)?check\(\s*"(\w+)"', body), False


def build(folder):
    catalog = {}
    for slug, (short, title, lang, names) in PROJECTS.items():
        key = 'cs61a-' + slug.replace('_', '-')
        groups = {}
        with ZipFile(folder/(slug+'.zip')) as archive:
            conf = json.loads(archive.read(slug+'/grader.json'))
            assert (conf['assignment'], conf['offering']) == (slug, '61a-fa26')
            discover = python_tests if lang=='Python' else animator_tests
            for label, (q, section, tests, interactive) in zip(names, discover(archive, slug), strict=True):
                assert q not in groups and tests and len(tests)==len(set(tests)), (slug, q)
                optional = q.startswith('qec') or (slug=='hog' and q=='q12')
                groups[q] = dict(title=label, optional=optional, interactive=interactive, selectors=[section], tests=tests)
        digest = sha(json.dumps([groups, sha((folder/(slug+'.zip')).read_bytes())]).encode())[:12]
        catalog[key] = dict(title=title, code=short, directory=slug, lang=lang, course=groups,
                            courseVersion=f'cs61a-fa26-{slug}-course-{digest}')
    from extended import attach
    for entry in catalog.values():
        if entry['directory'] != 'hog_contest':
            attach(entry['directory'], entry)
    return catalog


def standalone(catalog):
    # A single download identifies the original project by its public grader metadata.
    cli = (HERE/'mograde.py').read_text(encoding='utf-8')
    marker = next(line for line in cli.splitlines() if line.startswith('SPEC = '))
    entries = {g['directory']:dict(id=k,**g) for k,g in catalog.items()}
    data = json.dumps(entries,ensure_ascii=False,indent=2)
    # Store shared files only once, addressed by the same hashes as the manifest.
    sources = {}
    for entry in catalog.values():
        for path, digest in entry.get('extraFiles', {}).items():
            local = 'extra_animator.gleam' if path == 'test/mograde_extra.gleam' else path
            content = (HERE/local).read_bytes()
            assert sha(content) == digest, 'Regenerate projects.json after editing extra tests'
            sources[digest] = content.decode('utf8')
    cli = cli.replace('EMBEDDED = {}', 'EMBEDDED = ' + repr(sources))
    preamble = '''PROJECTS = json.loads(r"""'''+data+'''""")
try:
    info = json.loads((ROOT / 'grader.json').read_bytes())
    if info.get('offering') != '61a-fa26':
        raise ValueError
    SPEC = PROJECTS[info['assignment']]
except (OSError, ValueError, KeyError, TypeError, AttributeError):
    sys.exit('请把 mograde.py 放到 2026 秋季原版项目的 grader.json 旁边，再运行命令。')'''
    return cli.replace(marker, preamble)


if __name__=='__main__':
    data = build(Path(sys.argv[1]))
    (HERE/'projects.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(standalone(data), encoding='utf-8')
