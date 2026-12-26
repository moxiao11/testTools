"""Fetch only the pinned public Berkeley skeleton and library. Never overwrite an answer."""
import hashlib
from pathlib import Path, PurePosixPath
import shutil
import sys
import tempfile
import urllib.request
import zipfile

if sys.version_info < (3, 11):
    raise SystemExit('请安装 Python 3.11 或更新版本，再运行 python3 mograde.py。')


SOURCES = {
    'skeleton-fa26': ('c373ed274ae54939aeee37ac68e6844d8fe3ef20',
                      'a9527fa6f011359ab18e7398baa6015708ca8181eec508c092e90da2d8ee90e9'),
    'library-fa26': ('7d9a380f3d881630a8cbf6382945a2d27618e728',
                     'dd4819110e739e2d6adfa9180b0a3f39beeb5ab76eb8bb5815dfc5794d160682'),
}


def download(base, repo):
    rev, expected = SOURCES[repo]
    cache = base/'.cache61b'
    cache.mkdir(exist_ok=True)
    target = cache/f'{repo}-{rev}.zip'
    if not target.exists():
        print(f'正在获取 Berkeley-CS61B/{repo} …', flush=True)
        url = f'https://codeload.github.com/Berkeley-CS61B/{repo}/zip/{rev}'
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            archive = Path(tmp)/'download'
            with urllib.request.urlopen(url, timeout=90) as res, archive.open('wb') as out:
                shutil.copyfileobj(res, out)
            verify(archive, expected)
            archive.replace(target)
    else:
        verify(target, expected)
    return zipfile.ZipFile(target)


def verify(path, expected):
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != expected:
            raise ValueError(f'文件校验失败，已停止。请检查 {path} 和作业包版本。')


def unpack(archive, prefix, dest):
    count = 0
    for entry in archive.infolist():
        if entry.is_dir():
            continue
        name = PurePosixPath(entry.filename)
        rel = PurePosixPath(*name.parts[1:])
        if not rel.is_relative_to(prefix):
            continue
        path = dest/rel.relative_to(prefix)
        if not path.resolve().is_relative_to(dest.resolve()):
            raise ValueError('压缩包内路径超出作业目录。')
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            continue
        # Publish the fully written file without replacing an existing one.
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            local = Path(tmp)/'new'
            with archive.open(entry) as source, local.open('xb') as out:
                shutil.copyfileobj(source, out)
            try:
                path.hardlink_to(local)
                count += 1
            except FileExistsError:
                pass
            except OSError:  # Volumes without hard links.
                with path.open('xb') as out, local.open('rb') as source:
                    shutil.copyfileobj(source, out)
                count += 1
    return count


def setup(root, spec):
    with download(root.parent, 'skeleton-fa26') as archive:
        count = unpack(archive, spec['folder'], root)
    with download(root.parent, 'library-fa26') as archive:
        unpack(archive, '.', root.parent/'library-fa26')
    print(f"{root.name} 已就绪，新增 {count} 个起始文件，原有文件保留。")
