# MoGrade · CMU 10-414/714 HW0–HW4

[在线自测](https://mograde-hw0.mograde-hw0.workers.dev/) · [中文版 Colab](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-local.ipynb) · [中文直译版](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-zh.ipynb) · [课程原版](https://github.com/dlsyscourse/hw0/tree/64862053e2d82ca465307a76b25ef0bd30dd08fb)

面向自学者的非官方测评。HW0 六道题共 23 个检查点。代码在你的 Colab 或电脑中运行，MoGrade 评分接口只接收计算结果或测试计数，另行绑定设备后可私下同步源码，不向 CMU 提交。成绩按每题历次提交中通过检查点最多的那一次统计。客户端的结果可自行构造，适用于自测，不宜用于正式考试。

## MoGrade 加测

在网站的作业编号旁切到「加测」，或打开最新版自测笔记本末尾的加测单元。使用原来的登录和密钥，按需运行任意组。每组分别记录单次最佳成绩，加测与原题的分数、历史和进度相互独立。加测只需 CPU，HW3 和 HW4 请先按笔记本要求编译对应后端。

| 加测成绩页 | 三组练习 | 检查点 |
| --- | --- | --- |
| [HW0](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw0&track=extra) | 加法与广播、Softmax 损失、SGD 原地更新 | 9 |
| [HW1](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw1&track=extra) | 张量形状与轴、拓扑排序、梯度累加 | 9 |
| [HW2](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw2&track=extra) | LogSumExp、Flatten、图像变换 | 9 |
| [HW3](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw3&track=extra) | 视图与内存共享、CPU 归约、矩阵乘法 | 9 |
| [HW4](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw4&track=extra) | 非对称填充、翻转与偏移量、词典与分批 | 9 |

每个检查点使用固定的小样本，客户端只发送数值结果，出错时对应位置发送空值，错误详情留在本地。Worker 验证结果形状和数值，加测记录只保存通过情况。用例与基准公开，供个人练习。以 HW1 为例，在新版笔记本准备并连接后运行以下命令。

```python
!python3 -m mograde extra hw1 -k compute_gradient  # 只交梯度这一组
!python3 -m mograde extra hw1                      # 提交全部三组
!python3 -m mograde status hw1 --extra             # 只查加测
```

### 如何自己加用例

在 [public/mograde_extra.py](public/mograde_extra.py) 对应组的列表中追加一个三元组。依次填写中文名称、调用作业代码的函数、期望值。例如给 HW0 的 `add` 组补充一项。

```python
("正负数抵消", lambda: ml.add(7, -7), 0),
```

用例应能独立运行，使用固定的小型数值输入，不读用户文件。调整对应作业的 `VERSIONS`（例如 `VERSIONS["hw0"] = "hw0-extra-v2"`），避免与旧版加测成绩混算。然后在仓库根目录运行以下命令。

```bash
python3 public/mograde_extra.py > worker/extra.json
npm test
npm run build
```

将客户端与生成的基准一起提交。发布 Worker 后，同步更新中文作业仓库中生成脚本固定的客户端提交号，重新生成自测版。原课用例和评分版本无需改动。

## HW1–HW4

| 作业 | 主题 | 提交项 | 入口 |
| --- | --- | --- | --- |
| HW1 | 自动微分 | 6 | [Colab 本地同步版](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw1/hw1-local.ipynb) · [成绩](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw1) |
| HW2 | 神经网络库 | 19 | [Colab 本地同步版](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw2/hw2-local.ipynb) · [成绩](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw2) |
| HW3 | NDArray 与 CUDA | 9 | [Colab 本地同步版](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw3/hw3-local.ipynb) · [成绩](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw3) |
| HW4 | 卷积与序列模型 | 10 | [Colab 本地同步版](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw4/hw4-local.ipynb) · [成绩](https://mograde-hw0.mograde-hw0.workers.dev/?hw=hw4) |

保存 Colab 副本，运行「环境准备」「载入代码」和连接单元，在隐藏输入框粘贴本站密钥。每份作业沿用课程原有的提交项。以 HW1 的前向传播为例，在作业目录中运行以下单元。

```python
import mograde
mograde.login(hw="hw1")
!python3 -m mograde submit hw1 -k "forward"
!python3 -m mograde status hw1
```

HW1–HW4 用课程公开的 pytest 测试自测，无法复现 CMU 私有评分。客户端按 [测试清单](worker/course.json) 核验测试文件版本，重跑选中的测试，每个测试函数对应一个检查点。评分请求只同步各函数的通过、失败和可选 GPU 跳过数量。HW3 的 CUDA 项需要 GPU，整组跳过时不提交。HW4 在无 GPU 时允许跳过课程标明可选的 GPU 用例。测试未完整收集时不提交。HW0 仍由服务端按数值基准判分。

同一密钥可用于五份作业。成绩按用户、作业版本和提交项分别保存。题面与直译版见[中文作业仓库](https://github.com/moxiao11/CMU10-414-714)。

## HW0–HW4 代码同步

1. 用 GitHub 登录，展开「代码同步」。在新电脑按[同步指南](https://github.com/moxiao11/CMU10-414-714/blob/main/local/README.md)绑定并监听作业文件。设备密钥只允许上传，180 天有效。一个账号绑定一台电脑，重新绑定使旧设备密钥失效。
2. 确认本机已校验后，在 [Colab 本地同步版](https://colab.research.google.com/github/moxiao11/CMU10-414-714/blob/main/hw0/hw0-local.ipynb) 运行「环境准备」和「载入代码」。从[获取密钥](https://mograde-hw0.mograde-hw0.workers.dev/#key)生成允许读取源码的 Colab 密钥，粘贴到隐藏输入框。测试、提交和加测前会自动拉取源码。请核对版本号，只在可信运行时使用密钥。使用 Drive 或手动上传时，按题面运行连接单元。
3. 每题运行原课的 `pytest` 测试单元，再运行下一条提交命令。命令已经预填，结果会逐项显示。最后一格查询成绩，切回网页时也会自动刷新。
4. 访客成绩关联当前浏览器的 Cookie，有效期 30 天。退出、清除 Cookie 或更换浏览器会失去访问权限。密钥 24 小时有效，重置或撤销立即生效。重连后请重新运行准备和连接单元。

以第 4 题为例，沿用原课的题目选择器。第 6 题需单独编译 C++ 扩展。

```python
!python3 -m pytest -k "softmax_regression_epoch and not cpp"
!python3 -m mograde submit hw0 -k "softmax_regression_epoch and not cpp"
!python3 -m mograde status hw0
```

## HW0 本机或旧版笔记本

原课的 `mugrade` 和本站的 `mograde` 是两个独立的服务，密钥不可混用。保留直译版的同学可点网页中的题目，展开「仍在使用直译版？」获得单独的提交代码，自测时跳过原课提交单元。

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

Worker 同时提供 Vue 静态页面和 Hono API。基准只放在 Worker Secret，D1 持久化会话摘要、密钥摘要和每次提交的通过情况，独立的源码接口会存储用户主动同步的源码包。每个 IP 每分钟最多 60 次 API 请求，源码上传上限 256 KiB，其余请求体上限 8 KiB。不要在公开仓库提交参考解答、密钥、数据库、提交结果或含有密钥的笔记本。

部署前应用 `migrations/0002_sources.sql`。默认用 D1 保存 ZIP，每个 GitHub 用户每份作业保留最近 10 个版本。上传和拉取使用 SHA-256 核对内容，服务端不执行源码。网页可下载或选择版本，更新源码后自动解除选择。访客和旧版评分密钥不能读取源码。撤销设备密钥会停止后续上传，已存版本仍保留。

要切到 R2，在部署配置的 `r2_buckets` 增加绑定 `{"binding":"SOURCES","bucket_name":"私有桶名"}`，保持桶私有。新版本写入 R2，D1 继续保存索引和旧版数据。仍有 R2 版本时请保留绑定。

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

## GitHub 登录

点击右上角的「GitHub 登录」后，授权成功会返回当前作业。从密钥弹窗进入时，登录后会再次打开弹窗。登录成功后，请用账号下生成的 MoGrade 密钥连接 Colab。成绩按 GitHub 数字 ID 保存，更改用户名或更换浏览器后，登录同一账号即可查看记录。

访客可继续做题，原有访客成绩和密钥不会转移到 GitHub 账号。退出 GitHub 后，如果浏览器里的访客会话仍在有效期内，页面会恢复访客进度。共享电脑上请同时退出访客，离开 Colab 前可调用 `mograde.logout()`。

### 部署者配置

GitHub App 或 OAuth App 的回调地址为 `https://你的域名/api/callback`。只使用公开的用户信息，无需申请仓库权限、邮箱权限或安装到仓库。站点使用授权码和 PKCE 完成登录，取到用户 ID 和用户名后即丢弃 GitHub 令牌。浏览器会话有效期为 30 天。

通过以下命令分别录入 GitHub 应用的 Client ID 和 Client secret。请勿将密钥写入源码、前端或公开仓库。两项都配置后登录入口才会显示。

```bash
npx wrangler secret put GITHUB_CLIENT_ID -c wrangler.prod.local.json
npx wrangler secret put GITHUB_CLIENT_SECRET -c wrangler.prod.local.json
```

## Berkeley CS 61A · 2026 秋季

[中文作业包](https://moxiao11.github.io/courses/cs61a/) · [命令行密钥](https://mograde-hw0.mograde-hw0.workers.dev/?hw=cs61a-hw01#key)

在解压后的 hw01 目录运行以下命令。CLI 需要 Python 3.12 或更高版本。Gleam 作业还需要 Gleam 和 Node.js。

```bash
python3 mograde.py test 1
python3 mograde.py login
python3 mograde.py submit 1
python3 mograde.py status
python3 mograde.py test 1 --extra
python3 mograde.py test --extra --all
python3 mograde.py submit --extra --all
python3 mograde.py status --extra
```

test 在本机离线测评，Gleam 首次获取依赖需要网络。submit 会重跑测试，向 /api/61a/submit 发送题号、版本和检查点布尔值。原题与加测分别记录，选做题不进入必做分母。省略题号运行全部必做编程题，--all 包含选做。未通过项目也会上报。语法错误、测试收集不完整、超时或意外跳过不会提交。客户端可被修改，仅供自测。

部署前应用 migrations/0003_cs61a.sql。通过 GitHub 登录后生成的 ma_ 密钥有效期为 30 天，仅允许查看和提交本人的 CS 61A 自测成绩。服务端只保存摘要。重新生成或撤销即停用旧密钥。该密钥无法读取源码、管理设备或提交其他课程成绩。

HW01–HW09 的 40 道编程题共含 2,669 个公开加测点，其中选做 175 个。加测全部在本机执行，使用 `--verbose` 查看完整输出。网页可按次回看并筛选未通过项。HW01 的初版 8 项记录在加测页单独查看，`cs61a/legacy.json` 保留初版题名和版本。HW06 Q1 和 HW10 为问卷。

### Lab 00–11

[Lab 目录](https://moxiao11.github.io/courses/cs61a/#lab)和 [Reading 清单](https://moxiao11.github.io/courses/cs61a/#reading)跟随 [Fall 2026 课程表](https://cs61a.org/fa26/)。Lab 和 HW 共用登录密钥，各自保存提交记录。Lab 的 67 道可测题共有 90 个检查点，包含 12 道交互题。没有评分用例的问卷、小测、环境图和自由扩展保留在中文题面。

进入 lab00 目录后，可以先做第一题。

```bash
python3 mograde.py unlock 1
python3 mograde.py test 1
python3 mograde.py test --all
python3 mograde.py submit --all
```

交互题通过课程自带的 `pytest --unlock` 在本机作答。未答完的交互题不上传，其他已测试题照常记录。实验的加测覆盖 55 道编程题。

### Project 和 Contest

[项目目录](https://moxiao11.github.io/courses/cs61a/#project)提供 Hog、Cats、Ants 和 Animator 两种版本的指南。下载并解压原课项目，把[通用测评脚本](https://moxiao11.github.io/assets/downloads/CS61A-project.py)保存为 `mograde.py`，放到 `grader.json` 旁边。整套作业包里也有这份脚本，位置在 `Projects/mograde.py`。

在项目目录运行 `python3 mograde.py test 1`，确认后用 `python3 mograde.py submit 1` 保存第一题的结果。遇到交互题先执行 `python3 mograde.py unlock 1`，把题号换成要作答的那一题。Cats 的各题都要先完成这一步。

Animator 两个版本各自记录 Q1–Q12。Q9–Q11 只检查界面标识，Q12 检查扩展说明，部署和录像请参照原课要求。[Hog 策略赛](https://moxiao11.github.io/courses/cs61a/#contest)只记录策略格式检查结果，不计算胜率或提交排行榜。

### Lab 和 Project 加测

`python3 mograde.py test --extra --all` 会在本机运行本次实验或项目的全部加测。把 `test` 换成 `submit` 可保存结果，`python3 mograde.py status --extra` 查看最佳成绩。只测某题时用题号替换 `--all`，例如 `python3 mograde.py test q8a --extra`。

Lab 00–11 共 1,848 个检查点，跳过交互问答。Hog 从 Q1 开始，Cats 和 Ants 包含选做题，Animator 两个版本分别记录解释器 Q1–Q8。项目脚本已内嵌加测，运行时按需写入临时测试文件，退出时清理本次生成的文件。旧项目直接更新脚本即可。策略赛仍只检查格式。

### 扩展题目和用例

- 修改 Lab 或项目的 Python、SQL 用例后重建对应清单。Gleam 用例先运行 `python3 cs61a/generate_more.py`。Lab、Project 和 HW 的原题版本号都不依赖加测内容。


- 在本地准备 `fa26/hw01.zip` 至 `hw09.zip`，另将 `lab00.zip` 至 `lab11.zip` 放进 `fa26/labs`。运行 `python3 cs61a/labs.py /path/to/fa26/labs` 生成 Lab 清单。
- 将原版 `hog.zip`、`cats.zip`、`ants.zip`、`animator.zip`、`animator-ts.zip`、`hog_contest.zip` 放进 `fa26/projects`。运行 `python3 cs61a/projects.py /path/to/fa26/projects` 更新项目测试清单。
- 博客仓库运行 `python3 scripts/build-cs61a.py /path/to/fa26 /path/to/testTools/cs61a` 生成单份和整套下载包。原课起始文件及英文注释原样打包，中文说明放在 README 里。

- cs61a/catalog.py 定义原题映射。用 python3 cs61a/catalog.py /path/to/fa26 从 hw01.zip 到 hw09.zip 生成 catalog.json，检查上游版本及题名后提交清单。
- Python 和 SQL 在 `cs61a/extra_hwNN.py` 中用 `register(globals(), 'hwNN')` 注册，通过 `case(题号, 中文名称, 检查函数, *参数)` 新增用例。每个检查函数的首个参数为被测模块。用例名在每道题中须唯一，示例见 `extra_hw01.py`。
- Gleam 修改 `cs61a/generate_gleam.py` 后执行 `python3 cs61a/generate_gleam.py`，两份生成的测试文件也要提交。下载包中的运行入口为 `test/mograde_extra.gleam`。
- 更新用例后重新生成清单和博客下载包，同步更新 Worker。加测文件摘要参与加测版本号，原题成绩不受影响。
- npm test 使用临时数据库验证隔离、分数与请求校验。正式密钥、会话和学生源码不应放入仓库。

## 博客学习进度

在 [手记首页](https://moxiao11.github.io/#progress) 点「连接 MoGrade」，登录 GitHub 后确认账号，再点「允许查看进度」。没有测评记录时从 Lab 00 开始。提交后回到博客会刷新，也可以手动点「刷新」。

- CS 61A 按 HW、Lab 和 Project 分开计数。Animator 完成任一语言版本就算一项，两种语言的测试不能拼在一起算。问卷、竞赛、选做和加测不影响完成数。
- CMU 按 HW0 到 HW4 统计。每份作业取当前版本各必做题的最好成绩，全部通过才记作完成。
- 博客只获取完成数、最近提交的作业和时间，以及接着做哪一份。页面不会接收 GitHub 登录凭据、单题结果、源码或命令行密钥。
- 浏览器把只读授权保存在当前标签页的 sessionStorage。授权最长有效 12 小时，断开连接或退出对应的 MoGrade 会话会使它失效。公开仓库不保存个人进度。

本地联调时，在博客目录用 `PORT=4378 npm run dev` 启动网站，再在本仓库运行 `npm run build`、`npm run db` 和 `npx wrangler dev --local --ip 127.0.0.1 --port 8797`。部署前先应用 `0004_blog_progress.sql`。线上进度接口只对 `https://moxiao11.github.io` 允许跨域读取。

## 博客作者登录

手记通过 `/api/blog/connect?mode=editor` 使用现有 GitHub 登录。编辑权限绑定作者的 GitHub 数字 ID。展示名、访客会话、学习进度授权和作业提交密钥都不能换取编辑权限。编辑授权最多保留 12 小时，退出编辑只撤销当前编辑授权，退出对应的 MoGrade 会话会撤销其关联授权。

`0005_blog_editor.sql` 创建独立的编辑授权、碎碎念和近况表。公开的 `GET /api/blog/desk` 返回近况和已发布的文字，首页只取最新三条，归档按编号翻页。配图通过 `GET /api/blog/photo/:id` 读取。浏览器只在作者点发布时提交内容，写入时检查版本号。新部署的空库可以直接在编辑器里填写第一条近况。

### 博客长文与云草稿

[写作台](https://moxiao11.github.io/write/) 与碎碎念使用同一份作者授权。部署时先应用 `0009_blog_articles.sql`。迁移只新建 `blog_articles` 和 `blog_article_images`，不改作业、成绩和登录表。

- `GET /api/blog/posts` 读取公开的文章清单。`?full=1` 同时返回正文，供站内检索。`GET /api/blog/posts/:id` 和 `GET /api/blog/posts/:id/image/:image` 读取公开版本及其配图。
- `GET /api/blog/studio/list`、`GET /api/blog/studio/:id` 及对应的 `/image/:image` 需要博客作者授权。列表带有 `after` 游标，下一页使用 `?after=…`。
- `PATCH /api/blog/studio/:id` 处理 `save`、`publish`、`withdraw`、`revert` 和 `delete`。保存和发布都需要客户端提供当前 `revision`、唯一的 `requestId` 和文章。连接中断后用同一编号重试。收到 409 时请保留本机副本并重新打开云端新版。
- 保存只改工作副本。发布时将公开内容和所引用配图一起写入 D1。撤回后原链接返回 404。还原会用公开版覆盖工作副本。删除仅适用于未发布或已撤回的草稿，图片随之清理。
- 正文最多 100000 个 UTF-16 代码单元，UTF-8 编码后上限为 300000 字节。每篇最多 8 张 WebP 配图，含封面，每张不超过 360000 字节。5 MiB 的请求上限只用于写作台，不改变作业提交限制。

使用前面的本地联调端口，在测试数据库里演练发布与撤回。`npm test` 使用独立数据库验证作者权限、草稿与配图隔离、重试、并发冲突和翻页。

## CS 61B 自测

2026 秋季版使用 JDK 25 和 Python 3.11+。学生在解压后的每份作业目录运行 `python3 mograde.py setup`，再运行 `python3 mograde.py test` 或 `python3 mograde.py test --extra`。首次准备按指定提交获取并校验 Berkeley 的两个公开归档，已存在的文件保持原样。JDK 依次查找 `JAVA_HOME`、`PATH`、`~/.local/share/mograde/jdk-25`。

`cs61b/catalog.py` 列出公开 JUnit 方法和题号，`cs61b/cases/` 存放逐题自编用例。修改后运行 `python3 cs61b/catalog.py`，再到博客仓库运行 `python3 scripts/build-cs61b.py ../testTools/cs61b`，一起发布清单和作业包。运行 `npm test`、`npm run build` 与 `python3 -m unittest discover -s tests -p 'test_cs61*_cli.py'` 检查服务、界面和客户端。

`/api/61b` 只保存客户端回报的检查结果，适合个人自测。基础和加测分别计分，按题保留单次最佳。密钥单独签发和撤销。迁移 `0006_cs61b.sql` 新增专用密钥和进度授权表。旧的博客授权保持原有范围，重新连接后才包含 21 份必做编程练习的汇总。选做项目、加测及人工检查不计入这项进度。

## 随身听的榜单

`GET /api/radio/charts` 按需读取网易云四个公开榜单的页面，返回所属榜单、排名、歌曲编号、歌名和歌手。结果在访问节点缓存三小时，部分失败时十五分钟后重试。这个接口不接收用户传入的地址、账号、歌单或文件，也不请求音频。

## 博客公开歌单

博客作者在「我的手记」的「公开歌单」中批量选择 MP3，检查曲名和歌手后发布。公开的 `GET /api/blog/music` 列出已发布曲目，`GET /api/blog/music/:id` 支持音频拖动进度需要的字节范围。`PATCH /api/blog/music` 和 `DELETE /api/blog/music/:id` 都校验博客来源、作者授权和对应的 GitHub 登录会话。

音频和曲目信息保存在独立的 SQLite Durable Object `MusicLibrary`。本地和线上配置都保留 `wrangler.jsonc` 中的 `MUSIC` 绑定与 `blog-music-v1` 迁移。作者登录仍使用原 D1 里的会话。服务会移除文件开头的 ID3 标签，检查 MP3 帧，按音频内容去重，并将一首歌的各个分块放在同一事务写入。单首上限 16 MiB，歌单最多 100 首、合计 256 MiB。下架会删除对应曲目和音频分块。公开文件可能已被收听者保存。

## CSAPP 第三版自测

[中文实验目录](https://moxiao11.github.io/courses/csapp/)按 [CS:APP3e 实验目录](https://csapp.cs.cmu.edu/3e/labs.html)列出 9 份实验。8 份原课自学包可自动测评。Attack Lab 提供个人进度记录。运行环境、学生命令和各实验限制见[前言](https://moxiao11.github.io/courses/csapp-frontend/)。

`csapp/handouts.json` 只保存自学包的公开下载地址和 SHA-256。`setup_csapp.py` 校验后只补缺失项。每次测试从缓存还原到临时目录，仅复制本题目标文件。Shell、Proxy 使用单独的用户、PID 和网络命名空间，禁止在宿主机直接运行原版代理驱动。评测客户端只适合在自己的机器上测试自己的程序，不能作为运行不可信投稿的沙箱。

| 实验 | 公开工具及计数 | 本站补充 |
| --- | --- | --- |
| Data | `dlc -Z` 和 `btest`，13 个函数 | |
| Bomb | 离线自学程序，6 个阶段 | |
| Attack | 五阶段个人登记，不自动测评 | |
| Architecture | SEQ 和 PIPE 的样例、回归、正确性与性能，11 组 | YIS 上运行 3 个程序，每个程序检验两组输入 |
| Cache | `test-csim` 逐组比对三项数据，`test-trans` 分开判断正确性与缺失次数，共 14 项 | |
| Performance | `driver` 检查旋转、平滑，显示原课 CPE 与加速比 | |
| Shell | `sdriver.pl` 对照 `tshref`，16 条轨迹 | |
| Malloc | `mdriver` 明确指定 2 条公开序列 | 8 个分配器用例 |
| Proxy | `driver.sh` 校验 5 个文件、并发和缓存，共 7 项 | |

`/api/csapp/submit` 保存按题上报的布尔数组。原课公开测评的 71 个检查点按题取单次最佳。Architecture Q1 和 Malloc Q2 只在指定题号时补测，另计 11 个检查点。旧版 Performance Q2 和独立的 `bounds` 练习保留旧记录，退出主进度。

`/api/csapp/record` 仅允许网页登录用户登记自己的五阶段完成情况。更正后按最新记录显示，旧记录可回看。命令行不能代为登记或读取个人记录，博客的完成数和最近提交信息也不包含个人登记。

迁移 `0007_csapp.sql` 独立管理密钥和博客只读授权。旧的博客授权不会增加 CSAPP 访问范围。校内隐藏测试和正式分数不在此服务中。

更新实验时检查原包内容和兼容性，改动判定标准时提升 `catalog.py` 中对应实验的 `revision`。重建清单后同步网页、客户端和下载包。

```bash
python3 csapp/catalog.py
python3 -m unittest discover -s tests -p 'test_cs*_cli.py'
npm test
npm run build
cd ../blogs
python3 scripts/build-csapp.py ../testTools/csapp
npm test
```

## CS 61C 与 MIT 6.S081

[CS 61C](https://moxiao11.github.io/courses/cs61c/) 按 2026 秋季课表整理，选做 Lab 08 依原题采用 2025 秋季 Project 4。[MIT 6.S081](https://moxiao11.github.io/courses/6s081/) 使用 2021 秋季的十个 xv6 实验分支。准备环境和命令示例见两门课的前言。

下载后在实验目录中运行以下命令。`setup` 校验固定版本，遇到已有文件会保留。只做本地练习可以跳过登录和提交。

```bash
python3 mograde.py setup
python3 mograde.py test
python3 mograde.py test 1 --verbose
python3 mograde.py login
python3 mograde.py submit 1
python3 mograde.py status
```

- CS 61C 的 139 个原课公开检查点按原有测评程序的输出计数。87 个自测点单独保留，包括 10 份独立练习。原课 HW 在 PrairieLearn 上需要登录。Lab 08 保留课程的矩阵生成和输出比对，仅在找不到 Hive 参考程序时补算期望值。两组依赖校内 GIF 的测试不计入。
- MIT 的 68 个计分检查点从原始 `grade-lab-*` 生成。完整运行还核对 `make grade` 的分数。用时和书面回答按原脚本只检查文件格式。启动 xv6 使用 `python3 mograde.py qemu`。陷阱实验可以用 `python3 mograde.py asm > call.asm` 保留汇编清单。
- 提交仅发送作业编号、测评版本、类别和各项布尔值。每题保留单次最佳，并可按提交查看未通过项。退出码 0 表示本次全通过，1 表示有未通过项，2 表示执行或报告校验失败。执行失败不提交。
- 迁移 `0008_riscv_courses.sql` 为两门课单独保存密钥摘要与只读授权。路径为 `/api/61c` 和 `/api/6s081`。旧版博客连接需要重新授权才会显示新增课程。首页按整份练习显示完成数，CS 61C 分为 9 份含公开测评的练习和 13 份独立自测。混合实验的选做题只在 MoGrade 内单列。

### 维护测评清单

`riscv/pins.json` 记录来源提交和文件校验值。配套博客脚本可以从原站抓取校验后的起始代码，首次抓取需要访问 MIT Git 服务和 GitHub。日常重打下载包可复用已提交的单包，无需重新下载。修改测评语义时同步更新 `riscv/catalog.py` 中的版本字段。仅修改中文标题和说明不会改变成绩归属。

```bash
archive_dir=$(mktemp -d)
python3 ../blogs/scripts/build-riscv.py --archives "$archive_dir" --fetch --check
python3 riscv/catalog.py --archives "$archive_dir" --check
python3 -B -m unittest discover -s tests -p 'test_riscv_cli.py'
npm test
npm run build
```

更新起始版本时，先在新目录准备已校验的归档，运行 `catalog.py` 时去掉 `--check` 生成新清单，再用博客脚本重新打包。NumPy 用于验证卷积参考结果，完整实验运行还需要前言列出的本地依赖。
