"""Download only the selected self-study handout. Never replace a student's file."""

import hashlib
import io
import os
import shutil
import tarfile
import tempfile
import urllib.request
from pathlib import Path, PurePosixPath


def verified(data, spec):
    if hashlib.sha256(data).hexdigest() != spec["sha256"]:
        raise ValueError("原包校验失败，未解压。请核对课程版本并重新下载。")
    return data


def handout(spec, download=False):
    if "url" not in spec:
        return None
    cache = Path(os.getenv("XDG_CACHE_HOME") or Path.home() / ".cache") / "mograde/csapp"
    target = cache / (spec["sha256"] + ".tar")
    if target.is_file():
        try:
            return verified(target.read_bytes(), spec)
        except ValueError:
            if not download:
                raise ValueError("本地原包损坏，请重新运行 python3 mograde.py setup。") from None
    if not download:
        raise ValueError("请先运行 python3 mograde.py setup。")
    print("下载", spec["url"], flush=True)
    with urllib.request.urlopen(spec["url"], timeout=45) as res:
        data = verified(res.read(16 * 1024 * 1024), spec)
    cache.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=cache, delete=False) as tmp:
        tmp.write(data)
    os.replace(tmp.name, target)
    return data


def unpack(data, dest, prefix=""):
    # Hash-pinned small archives, including the nested sim.tar. Reject links and special files.
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        for entry in archive:
            path = PurePosixPath(entry.name)
            if path.is_absolute() or ".." in path.parts or not (entry.isfile() or entry.isdir()):
                raise ValueError("原包内有无法安全解压的项目。")
            path = path.relative_to(prefix)
            if entry.isdir():
                continue
            out = dest / path
            out.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(entry) as src, out.open("xb") as dst:
                shutil.copyfileobj(src, dst)
            out.chmod(0o755 if entry.mode & 0o111 else 0o644)


def prepare(spec, dest, download=False):
    lab = spec["folder"]
    data = handout(spec, download)
    if data is None:
        return
    unpack(data, dest, {"perflab": "", "bomblab": "bomb"}.get(lab, lab + "-handout"))
    if lab == "archlab":
        unpack((dest / "sim.tar").read_bytes(), dest)
    if lab == "bomblab":
        (dest / "answers.txt").touch()


def setup(spec, root):
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp)
        prepare(spec, source, True)
        count = 0
        for src in sorted(source.rglob("*")):
            rel = src.relative_to(source)
            dst = root / rel
            if dst.is_symlink():
                raise ValueError(f"{rel} 是符号链接，请换一个空目录解压实验包。")
            if src.is_dir():
                dst.mkdir(exist_ok=True)
            elif not dst.exists():
                with src.open("rb") as f, dst.open("xb") as out:
                    shutil.copyfileobj(f, out)
                shutil.copymode(src, dst)
                count += 1
        print(f"已就绪，新增 {count} 个文件，保留所有已有文件。")
