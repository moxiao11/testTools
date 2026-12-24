"""CS 61A Fall 2026: run public tests locally and record results on MoGrade."""
import argparse
from contextlib import ExitStack
import hashlib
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
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
SITE = 'https://mograde-hw0.mograde-hw0.workers.dev'
KEY = Path.home() / '.config/mograde/cs61a'
SPEC = json.loads((ROOT / 'mograde.json').read_text(encoding='utf-8'))
HW = SPEC['id']
EMBEDDED = {}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def api(route, key, payload=None):
    if not re.fullmatch(r'ma_[0-9a-f]{64}', key):
        raise ValueError('请使用 CS 61A 密钥。')
    # Cloudflare rejects urllib's default User-Agent on workers.dev (error 1010).
    req = urllib.request.Request(SITE+'/api/61a/'+route,
        data=json.dumps(payload).encode() if payload else None,
        headers={'Authorization':'Bearer '+key, 'Content-Type':'application/json',
                 'User-Agent':'MoGrade-CLI/1.0 (CS61A)'})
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


def grader_env():
    return {**os.environ, 'PYTHONPATH':str(ROOT/'.grader'), 'PYTEST_ADDOPTS':'',
            'PYTEST_DISABLE_PLUGIN_AUTOLOAD':'1','PYTHONDONTWRITEBYTECODE':'1'}


def run(cmd):
    p = subprocess.run(cmd, cwd=ROOT, timeout=120, text=True, errors='replace',
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        env=grader_env())
    return p.returncode, p.stdout


def remove_generated(path, original):
    # Keep any replacement or edits made while the tests were running.
    if not path.is_symlink() and path.is_file() and path.read_bytes() == original:
        path.unlink()


def check(groups, track, verbose=False):
    with ExitStack() as cleanup:
        if track == 'extra' and EMBEDDED:
            # The single project runner carries its tests. Never replace existing files.
            for name, digest in SPEC['extraFiles'].items():
                path = ROOT/name
                if path.resolve() != path:
                    raise ValueError(f'测试文件路径不是普通路径：{name}')
                content = EMBEDDED[digest].encode('utf8')
                if not path.exists():
                    with path.open('xb') as out:
                        out.write(content)
                    cleanup.callback(remove_generated, path, content)
        return run_checks(groups, track, verbose)


def run_checks(groups, track, verbose):
    if track == 'extra':
        for name, expected in SPEC['extraFiles'].items():
            raw = (ROOT/name).read_bytes().replace(b'\r\n', b'\n')
            if hashlib.sha256(raw).hexdigest() != expected:
                raise ValueError(f'{name} 与版本不符，请从同版作业包恢复加测文件。')
    pending = set()
    interactive = {test: q for q,g in groups.items() if g.get('interactive') for test in g['tests']}
    tests = [case for g in groups.values() for case in g['tests']]
    if SPEC['lang'] == 'Gleam':
        exe = shutil.which('gleam') or str(ROOT.parent/'.tools/gleam')
        selectors = [name for g in groups.values() for name in g['selectors']]
        if HW == 'cs61a-animator-ts' and {'q9', 'q10', 'q11'}.intersection(groups):
            if not (ROOT/'node_modules'/'vitest'/'package.json').is_file():
                raise ValueError('请在 animator-ts 目录运行 npm ci 安装测试依赖。')
        mode = ['test'] if track == 'course' else ['run', '-m', 'mograde_extra']
        rc, log = run([exe, *mode, '--', *selectors])
        rows = [(name, result=='pass') for result, name in
                re.findall(r'^  (pass|FAIL)  (\w+)\s*$', log, re.M)]
        if '    Running ' in log:
            log = log[log.rfind('    Running '):]
    else:
        if sys.version_info < (3, 12):
            raise ValueError('请用 Python 3.12 或更新版本运行。')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'results.xml'
            rc, log = run([sys.executable,'-m','pytest','-q','--tb=short','-p','no:cacheprovider',
                           '--junitxml='+str(path), *tests])
            if rc not in (0,1) or not path.exists():
                print(log)
                raise ValueError('未能完整执行测试，请先修复语法或环境错误。')
            rows = []
            for node in ET.parse(path).iter('testcase'):
                name = node.get('classname','').replace('.', '/')+'.py::'+node.get('name','')
                skip = node.find('skipped')
                if (name in interactive and skip is not None and node.find('error') is None
                        and 'still has locked examples' in skip.get('message','')):
                    q = interactive[name]
                    pending.add(q)
                    print(f'{q.upper()} 还没答完，本次不计分。先运行 python3 mograde.py unlock {q[1:]}')
                    rows.append((name, None))
                    continue
                if node.find('error') is not None or skip is not None:
                    print(log)
                    raise ValueError('测试发生错误或被跳过，不记录本次成绩。')
                rows.append((name, node.find('failure') is None))
    if sorted(name for name,_ in rows) != sorted(tests) or rc != int(any(ok is False for _,ok in rows)):
        print(log.rstrip())
        raise ValueError('测试项或退出状态不符，未提交。请检查原始文件和测试环境。')
    if rc:
        if track == 'course' or verbose:
            print(log.rstrip())
        else:
            print('\n'.join(log.splitlines()[:18]))
            print('完整失败信息请加 --verbose。')
    scores = dict(rows)
    return {q:[scores[name] for name in g['tests']] for q,g in groups.items() if q not in pending}


def report(groups, results, verbose=False):
    for q, values in results.items():
        g = groups[q]
        print(f"{q.upper()} · {g['title']}   {sum(values)}/{len(values)}")
        labels = g.get('labels') or [x.split('::')[-1] for x in g['tests']]
        details = [(i, name, ok) for i,(name,ok) in enumerate(zip(labels,values),1)
                   if verbose or 'labels' not in g or not ok]
        limit = len(details) if verbose else 8
        for i,name,ok in details[:limit]:
            print('  ✓ 通过' if ok else '  × 未通过', f'#{i:03}', name)
        if len(details)>limit:
            print(f'  另有 {len(details)-limit} 项未通过，追加 --verbose 查看全部。')
    print('合计', sum(map(sum, results.values())), '/', sum(map(len, results.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = ['login','logout','test','submit','status']
    if any(g.get('interactive') for g in SPEC['course'].values()):
        actions.append('unlock')
    parser.add_argument('action', choices=actions)
    parser.add_argument('question', nargs='?', help='题号，例如 1 或 q1。省略时测全部必做编程题。')
    parser.add_argument('--extra', action='store_true', help='独立加测')
    parser.add_argument('--all', action='store_true', help='包含选做题')
    parser.add_argument('--verbose', action='store_true', help='显示完整输出与所有检查点')
    args = parser.parse_args()
    track = 'extra' if args.extra else 'course'
    if track not in SPEC:
        parser.error('本作业尚未发布加测。')
    groups = SPEC[track]
    version = SPEC[track+'Version']
    page = '?hw='+HW+'&track='+track
    if args.action == 'logout':
        KEY.unlink(missing_ok=True)
        print('已移除本地密钥。若需要停用所有副本，请在网页撤销。')
        return 0
    if args.action == 'login':
        if not sys.stdin.isatty():
            parser.error('请在交互式终端登录，勿在命令参数中填写密钥。')
        print('请在浏览器用 GitHub 登录，生成 CS 61A 密钥：\n'+SITE+'/'+page+'#key')
        key = getpass.getpass('粘贴密钥并回车（输入隐藏）：').strip()
        api('status'+page, key)
        KEY.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w', dir=KEY.parent, delete=False) as tmp:
            tmp.write(key)
        os.replace(tmp.name, KEY)
        print('登录成功，CS 61A 全部练习共用此密钥。')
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
    if args.action == 'unlock':
        if track == 'extra':
            parser.error('加测无需解锁，请直接运行 test --extra。')
        if not args.question or not groups[q].get('interactive'):
            parser.error('请指定一道交互题的题号。')
        if sys.version_info < (3, 12):
            parser.error('请用 Python 3.12 或更新版本运行。')
        # Let the original interactive grader read answers directly from the terminal.
        return subprocess.run([sys.executable, '-m', 'pytest', '-p', 'no:cacheprovider',
                               '--unlock', *groups[q]['tests']], cwd=ROOT, env=grader_env()).returncode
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
        sys.exit('测试运行超过 120 秒，已停止。未提交。')
    except (OSError, ValueError, ET.ParseError) as exc:
        sys.exit('操作未完成：'+str(exc))
