# MoGrade · CMU 10-414/714 HW0

[在线自测](https://mograde-hw0.mograde-hw0.workers.dev/) · [中文版 Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-zh.ipynb) · [课程原版](https://github.com/dlsyscourse/hw0/tree/64862053e2d82ca465307a76b25ef0bd30dd08fb)

面向自学者的非官方测评。六道题共 23 个检查点。代码在你的 Colab 或电脑中运行，MoGrade 只接收计算结果，不向 CMU 提交。成绩按每题历次提交中通过检查点最多的那一次统计。客户端的结果可自行构造，适用于自测，不宜用于正式考试。

## 开始做题

1. 在中文版 Colab 中保存副本，按课程说明运行准备单元，编辑 `src/simple_ml.py` 或 `src/simple_ml_ext.cpp`。先用 `pytest` 做本地测试。
2. 打开[自测页](https://mograde-hw0.mograde-hw0.workers.dev/)，点击题目，生成并保存 MoGrade 提交密钥。请使用本站密钥，勿填写课程的 mugrade 密钥。访客成绩关联当前浏览器的 Cookie，有效期 30 天。退出、清除 Cookie 或更换浏览器会失去访问权限。
3. 在包含 `tests`、`data`、`src` 的作业根目录，新建 Colab 代码单元，粘贴网页中的命令。执行时在隐藏输入框中粘贴密钥。无需改动原版笔记本的提交单元。若只做自测，请跳过原来的 `mugrade submit` 单元。
4. 回到网页点「刷新」查看成绩和最近 30 次提交。密钥 24 小时有效，重置或撤销会立即使旧密钥失效。

在本机也可以从已安装课程依赖的作业根目录运行。首次运行前可先[查看客户端代码](public/mograde.py)。

```bash
curl -fsSL https://mograde-hw0.mograde-hw0.workers.dev/mograde.py -o /tmp/mograde.py
python3 /tmp/mograde.py add --server https://mograde-hw0.mograde-hw0.workers.dev
```

把 `add` 换成下表的函数名即可切换题目。全部完成后可使用 `all` 一次性运行。第六题及全部提交前需先执行 `make`。如果指定的函数无法正常执行，先修复本地报错，再次提交。

| 题目 | 函数名 | 检查点 |
| --- | --- | ---: |
| 加法 | `add` | 4 |
| MNIST | `parse_mnist` | 6 |
| Softmax 损失 | `softmax_loss` | 2 |
| Softmax 回归 | `softmax_regression_epoch` | 3 |
| 两层神经网络 | `nn_epoch` | 5 |
| C++ 版 Softmax 回归 | `softmax_regression_epoch_cpp` | 3 |

## 工作方式

客户端校验原版 `tests/test_simple_ml.py` 版本后，加载原版 `submit_*` 函数，在独立进程里将其输出收集成 JSON。Cloudflare Worker 按题校验数量、类型、形状和数值。MNIST 标签和维度精确比较，数值允许误差 `1e-5 + 1e-4 × |参考值|`。这是本站的规则，评分基准来自独立实现，和学校的评分服务相互独立。

Worker 同时提供 Vue 静态页面和 Hono API。基准只放在 Worker Secret，D1 持久化会话摘要、密钥摘要和每次提交的通过情况，不存储答案和源码。每个 IP 每分钟最多 60 次 API 请求，单次请求体上限 8 KiB。不要在公开仓库提交参考解答、密钥、数据库、提交结果或含有密钥的笔记本。

## 本地开发

使用 Node.js 22.19+、Python 3.10+、课程依赖和 C++ 编译器。准备一个私有的 HW0 参考实现目录，包含原版数据及测试，并先在该目录运行 `make`。参考实现不随此仓库发布。

```bash
npm ci
npm test
python3 scripts/reference.py /path/to/private/hw0
node scripts/configure.mjs
npm run dev
```

生成脚本先执行原作业六项测试，成功后写入 `.private/hw0.json`。配置脚本生成本地的 `.dev.vars` 和 `.private/secrets.json`。没有参考实现也能构建并查看页面，评分接口会拒绝提交。修改本地密钥后重启 Wrangler。使用运行地址做端到端测试会创建两个测试访客并写入提交记录。

```bash
python3 tests/smoke.py http://127.0.0.1:8787 /path/to/private/hw0
```

## 自行部署

首次部署到自己的 Cloudflare 账号时，在准备好评分基准后执行以下命令。如果已有同名资源，先检查归属，避免覆盖其他项目。

```bash
npx wrangler login
npx wrangler d1 create mograde-hw0 --location apac --update-config=false
node scripts/configure.mjs 你的数据库UUID
npm run deploy
```

后续发布直接使用 `npm run deploy`。数据库绑定保存在本地的 `wrangler.prod.local.json`，不要提交。若有自己的域名，配置客户端命令会使用打开页面时的域名。

默认使用访客模式。可选启用 GitHub OAuth，在自己的 GitHub OAuth App 设置回调地址为 `https://你的域名/api/callback`，用 `npx wrangler secret put GITHUB_CLIENT_ID -c wrangler.prod.local.json` 和同样方式的 `GITHUB_CLIENT_SECRET` 写入凭据。登录后使用 GitHub 数字 ID 关联记录，不保留 OAuth 访问令牌。访客成绩和 GitHub 账号成绩分开计算。
