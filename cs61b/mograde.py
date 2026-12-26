"""CS 61B 2026 秋季自测。在本地运行 Java 测试，可将检查结果保存到 MoGrade。"""
import argparse
import getpass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from setup61b import download, setup, SOURCES

ROOT = Path(__file__).resolve().parent
SITE = 'https://mograde-hw0.mograde-hw0.workers.dev'
KEY = Path.home() / '.config/mograde/cs61b'
SPEC = json.loads((ROOT / 'mograde.json').read_text(encoding='utf-8'))
HW = SPEC['id']


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def api(route, key, payload=None):
    if not re.fullmatch(r'mb_[0-9a-f]{64}', key):
        raise ValueError('请使用 CS 61B 密钥。')
    # Cloudflare rejects urllib's default User-Agent on workers.dev (error 1010).
    req = urllib.request.Request(SITE+'/api/61b/'+route,
        data=json.dumps(payload).encode() if payload else None,
        headers={'Authorization':'Bearer '+key, 'Content-Type':'application/json',
                 'User-Agent':'MoGrade-CLI/1.0 (CS61B)'})
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=20) as res:
            return json.load(res)
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise ValueError('密钥已撤销或失效，运行 python3 mograde.py login 重新登录。') from None
        if exc.code == 403 and b'error code: 1010' in exc.read(256):
            raise ValueError('Cloudflare 拦截了客户端请求（HTTP 403，1010），密钥尚未校验。请更新 mograde.py 后重试。') from None
        raise ValueError(f'MoGrade 请求失败（HTTP {exc.code}），请检查版本或稍后重试。') from None
    except (urllib.error.URLError, TimeoutError):
        raise ValueError('无法连接 MoGrade，请检查网络连接后重试。') from None


def java_tool(name):
    # Prefer the JDK selected by the student. A user-only installation needs no PATH change.
    binary = name + ('.exe' if os.name == 'nt' else '')
    if os.environ.get('JAVA_HOME'):
        selected = Path(os.environ['JAVA_HOME'])/'bin'/binary
        if selected.is_file():
            return str(selected)
    command = shutil.which(name)
    if command:
        return command
    local = Path.home()/'.local/share/mograde/jdk-25/bin'/binary
    if local.is_file():
        return str(local)
    raise ValueError(f'找不到 {name}，请安装 JDK 25 并配置 JAVA_HOME 或 PATH。')


def run(cmd, verbose=False):
    result = subprocess.run(cmd, cwd=ROOT, timeout=120, capture_output=True,
                            encoding='utf-8', errors='replace')
    log = result.stdout + result.stderr
    if log and (verbose or result.returncode or Path(cmd[0]).stem == 'java'):
        print(log if verbose else log[:1600], file=sys.stderr)
    if result.returncode:
        raise ValueError('编译或 JUnit 运行失败。请检查上面的错误，也可加 --verbose。')


def check(groups, track, verbose):
    if not (ROOT/'src').is_dir() or not (ROOT.parent/'library-fa26').is_dir():
        raise ValueError('请先运行 python3 mograde.py setup。')
    javac, java = java_tool('javac'), java_tool('java')
    rev = SOURCES['skeleton-fa26'][0]
    if not (ROOT.parent/'.cache61b'/('skeleton-fa26-'+rev+'.zip')).is_file():
        raise ValueError('缺少起始包缓存，请重新运行 python3 mograde.py setup。')
    tests = [test for group in groups.values() for test in group['tests']]
    with tempfile.TemporaryDirectory(prefix='mograde-') as dest:
        build = Path(dest)
        # Never score a possibly edited public test or a stale .class from IntelliJ.
        source = sorted((ROOT/'src').rglob('*.java'))
        if HW == 'cs61b-proj1a':
            source = [ROOT/'src/Deque61B.java', ROOT/'tests/LinkedListDeque61BTest.java']
        classes = {t.split('#')[0] for t in tests}
        with download(ROOT.parent, 'skeleton-fa26') as z:
            for name in sorted(classes - {'MoChecks'}):
                path = 'skeleton-fa26-'+rev+'/'+SPEC['folder']+'/tests/'+name.replace('.', '/')+'.java'
                test = build/(name.split('.')[-1]+'.java')
                test.write_bytes(z.read(path))
                source.append(test)
        helpers = {'Runner': 'Runner'}
        if 'MoChecks' in classes:
            helpers['MoChecks'] = track
        if HW == 'cs61b-proj1a':
            helpers['Probe'] = 'Probe'
        for name, file in helpers.items():
            test = build/(name+'.java')
            shutil.copyfile(ROOT/'mograde'/(file+'.java.txt'), test)
            source.append(test)
        cp = os.pathsep.join([dest, str(ROOT.parent/'library-fa26'/'*')])
        run([javac, '--release', '25', '-encoding', 'UTF-8', '-proc:none',
             '-d', dest, '-cp', cp, *map(str, source)], verbose)
        report = build/'results.tsv'
        run([java, '-ea', '-Djava.awt.headless=true', '-Xmx768m',
             '-Dverbose='+str(verbose).lower(), '-cp', cp, 'Runner', str(report), *tests], verbose)
        if not report.exists():
            raise ValueError('没有 JUnit 报告，未提交。')
        return parse_results(report.read_text(encoding='utf8'), groups)


def parse_results(text, groups):
    tests = [t for group in groups.values() for t in group['tests']]
    lines = text.splitlines()
    if not tests or len(tests) != len(lines) or len(set(tests)) != len(tests):
        raise ValueError('测试数目不匹配，未提交。')
    values = {}
    for test, line in zip(tests, lines):
        label, _, outcome = line.partition('\t')
        if label != test or outcome not in ('true', 'false'):
            raise ValueError('题目或结果不匹配，未提交。')
        values[test] = outcome == 'true'
    return {q: [values[t] for t in group['tests']] for q, group in groups.items()}


def report(groups, results, verbose=False):
    for q, values in results.items():
        g = groups[q]
        print(f"{q.upper()} · {g['title']}   {sum(values)}/{len(values)}")
        labels = g['labels']
        details = [(i, name, ok) for i,(name,ok) in enumerate(zip(labels,values),1)
                   if verbose or not ok]
        limit = len(details) if verbose else 8
        for i,name,ok in details[:limit]:
            print('  ✓ 通过' if ok else '  × 未通过', f'#{i:03}', name)
        if len(details)>limit:
            print(f'  另有 {len(details)-limit} 项未通过，追加 --verbose 查看全部。')
    print('合计', sum(map(sum, results.values())), '/', sum(map(len, results.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = ['setup', 'login', 'logout', 'test', 'submit', 'status']
    parser.add_argument('action', choices=actions,
                        help='setup 准备文件，test 自测，login 登录，submit 重测并保存，status 查成绩，logout 移除本地密钥。')
    parser.add_argument('question', nargs='?', help='题号，例如 1 或 q1。省略时测全部必做编程题。')
    parser.add_argument('--extra', action='store_true', help='独立加测')
    parser.add_argument('--all', action='store_true', help='包含选做题')
    parser.add_argument('--verbose', action='store_true', help='显示完整输出与所有检查点')
    args = parser.parse_args()
    if args.action not in ('test', 'submit') and (args.question or args.all or args.verbose):
        parser.error('只有 test 和 submit 可指定题号、--all 或 --verbose。')
    track = 'extra' if args.extra else 'course'
    if track not in SPEC:
        parser.error('本作业尚未发布加测。')
    groups = SPEC[track]
    version = SPEC[track+'Version']
    page = '?hw='+HW+'&track='+track
    if args.action == 'setup':
        setup(ROOT, SPEC)
        return 0
    if args.action == 'logout':
        KEY.unlink(missing_ok=True)
        print('已移除本地密钥。若需要停用所有副本，请在网页撤销。')
        return 0
    if args.action == 'login':
        if not sys.stdin.isatty():
            parser.error('请在交互式终端登录，勿在命令参数中填写密钥。')
        print('请在浏览器用 GitHub 登录并生成 CS 61B 密钥。\n'+SITE+'/'+page+'#key')
        key = getpass.getpass('粘贴密钥并回车（输入隐藏）：').strip()
        api('status'+page, key)
        KEY.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w', dir=KEY.parent, delete=False) as tmp:
            tmp.write(key)
        os.replace(tmp.name, KEY)
        print('登录成功，CS 61B 全部练习共用此密钥。')
        return 0
    if args.action in ('submit', 'status'):
        if not KEY.is_file() or KEY.is_symlink() or (os.name=='posix' and KEY.stat().st_mode & 0o077):
            raise ValueError('请先运行 python3 mograde.py login。')
        key = KEY.read_text().strip()
        summary = api('status'+page, key)
        if summary['version'] != version:
            raise ValueError('作业版本不一致，请下载最新作业包并保留已写代码。')
        if args.action == 'status':
            best = {s['problem']:s['best'] for s in summary['scores']}
            for q,g in groups.items():
                print(q.upper(), g['title'], best.get(q,'–'), '/', len(g['tests']))
            print(SITE+'/'+page)
            return 0
    if args.question:
        q = args.question.lower()
        if q.isdigit():
            q = 'q'+str(int(q))
        elif not q.startswith('q'):
            q = 'q'+q
        if q not in groups or args.all:
            parser.error('请单独指定编程题号：'+', '.join(groups))
        groups = {q:groups[q]}
    elif not args.all:
        groups = {q:g for q,g in groups.items() if not g['optional']}
    results = check(groups, track, args.verbose)
    if not results:
        print('没有可记录的结果。')
        return 1
    report(groups, results, args.verbose)
    if args.action == 'submit':
        response = api('submit', key, dict(hw=HW,track=track,version=version,results=results))
        if response.get('recorded') != len(results):
            raise ValueError('未确认写入，请用 status 核对。')
        print('本次结果已保存到', SITE+'/'+page+'#history')
    return int(len(results) != len(groups) or not all(all(checks) for checks in results.values()))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except subprocess.TimeoutExpired:
        print('测试运行超过 120 秒，已停止。未提交。', file=sys.stderr)
        sys.exit(2)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print('操作未完成，未确认提交。'+str(exc), file=sys.stderr)
        sys.exit(2)
