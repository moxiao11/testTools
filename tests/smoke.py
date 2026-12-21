"""集成测试。参数为运行中的站点和私有 HW0 参考目录，会创建两个访客。"""
import os
from pathlib import Path
import subprocess
import sys
import requests

server, work = sys.argv[1:]
client = Path(__file__).resolve().parents[1] / "public/mograde.py"
user, other = requests.Session(), requests.Session()


def post(path, session=user):
    r = session.post(server + "/api/" + path, json={}, timeout=15)
    r.raise_for_status()
    return r.json()


def view(session=user):
    r = session.get(server + "/api/dashboard", timeout=15)
    r.raise_for_status()
    return r.json()


assert view()["ready"]
assert user.post(server + "/api/token", json={}).status_code == 401
post("guest")
post("guest", other)
key = post("token")["token"]
subprocess.run([sys.executable, str(client), "all", "--server", server], cwd=work,
               env={**os.environ, "MOGRADE_TOKEN":key}, check=True)
assert sum(x["best"] for x in view()["scores"]) == 23
assert view(other)["history"] == []
headers = {"Authorization": "Bearer " + key}
body = {"problem": "add", "version": view()["version"], "values": [0, 0, 0, 0]}


def submit():
    return requests.post(server + "/api/submit", headers=headers, json=body, timeout=15)


assert submit().json()["passed"] == 0
assert sum(x["best"] for x in view()["scores"]) == 23
assert view()["history"][0]["passed"] == 0
body["values"] = []
assert submit().status_code == 400
post("token")
assert submit().status_code == 401
post("revoke")
assert not view()["active"]
post("logout")
assert not view()["history"]
print("通过：用户隔离、历史、最佳成绩、请求校验、密钥轮换、撤销及退出")
