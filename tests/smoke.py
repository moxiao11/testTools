"""集成测试。参数为运行中的站点和私有 HW0 参考目录，会创建两个访客。"""
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch
import requests

server, work = sys.argv[1:]
client = Path(__file__).resolve().parents[1] / "public/mograde.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(client.parent))
import mograde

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
with patch("getpass.getpass", return_value=key) as prompt:
    mograde.login(server)
    assert prompt.call_count == 1
assert os.environ.get("MOGRADE_TOKEN") == key
env = {**os.environ, "PYTHONPATH": str(client.parent)}
for problem in mograde.PROBLEMS:
    selector = problem if problem != "softmax_regression_epoch" else problem + " and not cpp"
    result = subprocess.run([sys.executable, "-m", "mograde", "submit", "hw0", "-k", selector],
                            cwd=work, env=env, check=True, capture_output=True, text=True)
    assert key not in result.stdout + result.stderr
    assert result.stdout.count("成绩已同步") == 1
    print(result.stdout.strip())
assert len(view()["history"]) == 6
summary = subprocess.check_output([sys.executable, "-m", "mograde", "status", "hw0"],
                                  cwd=work, env=env, text=True)
assert "23/23" in summary and "6/6" in summary and key not in summary
status_url = server + "/api/status"
assert requests.get(status_url, timeout=15).status_code == 401
assert requests.get(status_url, headers={"Authorization":"Bearer " + post("token", other)["token"]},
                    timeout=15).json()["scores"] == []
post("revoke", other)
headers = {"Authorization":"Bearer " + key}
assert "history" not in requests.get(status_url, headers=headers, timeout=15).json()
res = requests.post(server + "/api/token", headers=headers, json={}, timeout=15)
assert res.status_code == 401
mograde.logout()
assert "MOGRADE_TOKEN" not in os.environ
assert sum(x["best"] for x in view()["scores"]) == 23
assert view(other)["history"] == []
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
assert requests.get(status_url, headers=headers, timeout=15).status_code == 401
post("revoke")
assert not view()["active"]
post("logout")
assert not view()["history"]
print("通过：用户隔离、历史、最佳成绩、请求校验、密钥轮换、撤销及退出")
