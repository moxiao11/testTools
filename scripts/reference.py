"""从私有的、已通过官方测试的参考实现生成密钥文件。"""
from pathlib import Path
import os
import sys
import json
import subprocess

root = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(root / "public"))
from mograde import PROBLEMS, collect, VERSION

if len(sys.argv) != 2:
    sys.exit("用法 python scripts/reference.py /path/to/private/hw0")
os.chdir(sys.argv[1])
subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/test_simple_ml.py"], check=True)
values = collect(PROBLEMS)
if list(map(len, values.values())) != [4, 6, 2, 3, 5, 3]:
    sys.exit("检查点数量不匹配")
secret = json.dumps({"version": VERSION, "answers": values}, allow_nan=False, separators=(",", ":"))
os.umask(0o077)
(root / ".private").mkdir(exist_ok=True)
(root / ".private/hw0.json").write_text(secret)
print("已生成 .private/hw0.json，切勿提交到版本库。")
