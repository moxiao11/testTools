"""Prepare pinned course files. Never overwrite a student's work."""

import hashlib
import io
import os
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path, PurePosixPath


def verified(data, item):
    return hashlib.sha256(data).hexdigest() == item["sha256"]


def archive(item, root):
    if "url" not in item:
        data = (root / item["file"]).read_bytes()
        if not verified(data, item):
            raise ValueError("随包提供的 xv6 源码校验失败，请重新下载作业包。")
        return data
    folder = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "mograde/cs61c"
    path = folder / item["sha256"]
    if path.is_file():
        data = path.read_bytes()
        if verified(data, item):
            return data
    req = urllib.request.Request(item["url"], headers={"User-Agent": "MoGrade-CLI/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            if not r.geturl().startswith("https://"):
                raise ValueError("下载地址需要 HTTPS。")
            data = r.read(32 * 1024 * 1024 + 1)
    except (TimeoutError, urllib.error.URLError) as e:
        raise ValueError(f"下载 {item['file']} 失败，请检查网络后重试。{e}") from None
    if not verified(data, item):
        raise ValueError(f"{item['file']} 的内容与课程版本不符，未安装。")
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile(dir=folder, delete=False) as f:
        f.write(data)
    os.replace(f.name, path)
    return data


def members(data, prefix="", single=False):
    total = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for m in tar:
            name = PurePosixPath(m.name)
            if (
                name.is_absolute()
                or ".." in name.parts
                or "\\" in m.name
                or not (m.isfile() or m.isdir())
            ):
                raise ValueError("起始包含有非法路径或链接。")
            if m.isdir():
                continue
            total += m.size
            if total > 64 * 1024 * 1024:
                raise ValueError("起始包过大。")
            # GitHub adds one top-level directory. MIT's git archive does not.
            if single:
                name = PurePosixPath(*name.parts[1:])
            if prefix:
                if not name.is_relative_to(prefix):
                    continue
                name = name.relative_to(prefix)
            if not name.parts or ".git" in name.parts:
                raise ValueError("无效的起始文件。")
            yield name, tar.extractfile(m).read(), bool(m.mode & 0o111)


def add(root, name, data, executable=False):
    if root.is_symlink():
        raise ValueError(f"目录是符号链接，未写入 {root}")
    path = root
    for part in name.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"路径是符号链接，未写入 {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("xb") as f:
            f.write(data)
    except FileExistsError:
        if not path.is_file():
            raise ValueError(f"应为文件，请检查 {path}") from None
        return 0
    if executable:
        path.chmod(0o755)
    return 1


def setup(spec, root):
    files = spec.get("files", {})
    new = 0
    if "starter" in files:
        is_mit = spec["id"].startswith("6s081-")
        lab = (
            spec["id"][6:] if spec["id"].startswith("cs61c-lab0") and spec["id"] != "cs61c-lab08" else ""
        )
        inputs = list(members(archive(files["starter"], root), lab, not is_mit))
        if not inputs:
            raise ValueError("未找到起始代码。")
        for name, data, exe in inputs:
            new += add(root, Path("xv6") / name if is_mit else name, data, exe)
    if "oski" in files:
        data = archive(files["oski"], root)
        sample = {str(n): d for n, d, _ in members(data, "lab00", True)}
        new += add(root, Path("code.oski.py"), sample["code.py"])
    for key in ("venus", "logisim-evolution"):
        if key in files:
            pin = files[key]
            filename = Path("tools") / pin["file"]
            dest = root.parent if spec["id"].startswith("cs61c-lab") else root
            new += add(dest, filename, archive(pin, root))
            if not verified((dest / filename).read_bytes(), pin):
                raise ValueError(
                    f"保留了现有 {dest / filename}，但版本不同。请先移走此文件再运行 setup。"
                )
    if spec["id"].startswith("cs61c-hw"):
        new += add(root, Path("answers.txt"), b"?\n" * 5)
    print(f"已就绪，新增 {new} 个文件。已有代码和答案均已保留。")
