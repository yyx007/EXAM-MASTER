<p align="center">
  <img src="docs/assets/logo.svg" width="104" height="104" alt="EXAM-MASTER Logo">
</p>

<h1 align="center">EXAM-MASTER</h1>

<p align="center">一道题，一个更清晰的答案。</p>
<p align="center">轻量的 Python 网页题库 · 专注练习 · 模拟考试 · 手机单手操作</p>

EXAM-MASTER 把题库整理、日常刷题和考前复习放在同一个学习工作台。使用 **Flask + SQLite + Jinja**，页面由服务器直接渲染，搭配原生 CSS 与少量 JavaScript；安装 Python 依赖后即可运行，无前端构建步骤。

**[Docker 一键部署与更新](#docker)** · [本地 Python 启动](#快速开始)

## 本次重构

新版围绕“代码更少、题库管理完整、手机操作方便”重新整理了 Web 应用，保留登录、多用户学习记录和原有学习模式。


## 界面预览

以下截图来自当前运行中的系统，使用独立演示账号与仓库附带题库。桌面为 1440px 宽，手机为 390 × 844 的浏览器视口；截图中的作答仅用于展示。

### 桌面题库

统一搜索、组合筛选、收藏与 CSV 管理，直接进入题目练习或编辑。

![桌面题库：881 道原始题目、组合筛选与导入导出](docs/assets/desktop-library.png)

### 手机练习与考试

常见题目尽量一屏完成；长题保留正常字号与滚动空间。主要按钮高 52px，选项触控区域至少 56px，底部留出设备安全区。

<table>
  <tr>
    <th>专注练习</th>
    <th>逐题考试</th>
    <th>检查答题卡</th>
  </tr>
  <tr>
    <td><img src="docs/assets/mobile-practice.png" width="260" alt="手机练习：选项靠近下半屏，底部收藏与提交"></td>
    <td><img src="docs/assets/mobile-exam.png" width="260" alt="手机考试：每次一道题，底部上一题与下一题"></td>
    <td><img src="docs/assets/mobile-answer-sheet.png" width="260" alt="底部答题卡：查看已答和未答题目，确认后交卷"></td>
  </tr>
</table>

<details>
<summary>查看桌面题目编辑界面</summary>

题干、选项、答案、分类、难度和解析在同一张表单维护，支持单选、多选、判断与填空。

![桌面题目编辑：完整题目字段与解析维护](docs/assets/desktop-editor.png)

</details>

## 功能

| 模块 | 支持内容 |
| --- | --- |
| 题库管理 | 新增、编辑、删除；关键词搜索；题型、分类、难度组合筛选；分页；CSV 导入导出。 |
| 日常练习 | 随机未答、顺序续答、错题复习、收藏复习；提交后查看答案与解析；未提交答案保存为浏览器草稿。 |
| 模拟与限时考试 | 自定义题数、分类、题型和时长；答题草稿；到期自动交卷；结果与题目快照持久保存。 |
| 个人学习 | 收藏标签、答题历史、统计与个人记录重置；不同账号的学习记录独立保存。 |
| 账号管理 | 管理员可以搜索和新建账号、调整角色、启用或停用账号、重置密码。 |


## Docker

需要 Git、支持 Linux 容器的 Docker 和带 `--wait` 选项的 Docker Compose。Docker 部署的是网页端，Android 客户端仍单独构建。

### 首次部署

```bash
git clone https://github.com/yyx007/EXAM-MASTER.git
cd EXAM-MASTER
docker compose up -d --build --wait
```

已有项目目录时直接运行最后一行。启动成功后打开 [http://127.0.0.1:32220](http://127.0.0.1:32220)，注册账号后登录。Windows 也可直接双击项目中的 `deploy.cmd`。

### 一键更新

在通过 Git 克隆的项目目录里，Linux / macOS 运行 `sh deploy.sh`，Windows 双击 `deploy.cmd`。两种脚本都先用 `git pull --ff-only` 获取当前分支的更新，再构建镜像、启动服务并等待健康检查通过。下载 ZIP 的目录没有 Git 历史，脚本只部署目录内的代码。

GitHub 收到提交后，已经运行的网站会继续使用原版本，直到在部署机器上执行更新。更新遇到 Git 冲突时，脚本会在重新构建前停止。查看运行状态用 `docker compose ps`，查看日志用 `docker compose logs --tail 100 web`。

### 配置和数据

- 默认只允许本机访问。要让局域网内的手机访问，复制 `.env.example` 为 `.env`，设置 `EXAM_BIND=0.0.0.0`，重新执行部署命令，手机打开 `http://电脑的局域网IP:32220`。端口可用 `EXAM_PORT` 修改。服务允许自行注册，登录用户可编辑共享题库，请限制访问范围。
- 首次运行会从 `questions.csv` 导入题库。要从空题库开始，请在首次启动前在 `.env` 中设置 `EXAM_SEED_CSV=`。以后更新代码不会覆盖数据库里的题目。
- Compose 将 SQLite 数据库和自动生成的会话密钥保存在命名卷 `exam-master_data` 的 `/data` 中。也可以在 `.env` 中指定 `SECRET_KEY`。项目目录内已有的 `database.db` 不会自动复制进容器。
- 普通更新和 `docker compose down` 保留数据。**`docker compose down -v` 会删除数据卷。** 备份前新建空目录 `backups`，运行 `docker compose stop web` 暂停写入，再运行 `docker compose cp web:/data/. ./backups/`。完成后用 `docker compose start web` 恢复服务。请妥善保存备份和自定义的 `.env`。

## 快速开始

需要 **Python 3.10 或以上**。

```bash
git clone https://github.com/yyx007/EXAM-MASTER.git
cd EXAM-MASTER
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python app.py
```

<details>
<summary>Windows PowerShell 启动方式</summary>

克隆仓库并进入项目目录后运行：

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
```

</details>

打开 **[http://127.0.0.1:32220](http://127.0.0.1:32220)**，创建账号后登录。同一局域网中的手机可以访问 `http://电脑的局域网IP:32220`。

首次启动会创建 `database.db` 并导入 `questions.csv`。已有数据库会增量添加所需字段，保留原有账号和学习数据；清空题库后，重启不会重新导入原始 CSV。

### 管理员与账号管理

公开注册和升级前的账号均为普通用户。管理员额外拥有账号管理权限，普通用户仍可编辑共享题库。系统没有预设管理员或通用密码。

首次创建管理员时，在项目目录中使用与网站相同的 Python 环境和 `EXAM_DATABASE` 配置。按提示输入两次密码，至少 12 位。命令只新建账号，遇到同名用户会停止。

```bash
python -m flask --app app create-admin admin
```

使用 Docker Compose 时，在运行中的容器里执行 `docker compose exec web python -m flask --app app create-admin admin`。各数据库的账号相互独立。

登录后在侧栏选择**账号管理**，手机上先打开**更多**。也可以直接访问 [本机账号管理页](http://127.0.0.1:32220/admin/users)。管理员可以修改自己的密码，不能停用自己或取消自己的管理员权限。更改角色、停用或重置密码会使该账号的原有登录失效。停用后保留学习记录，重新启用即可继续使用。

### 配置

通过环境变量覆盖默认配置：

| 变量 | 默认值 | 用途 |
| --- | --- | --- |
| `PORT` | `32220` | 网页监听端口。 |
| `EXAM_DATABASE` | 项目目录下的 `database.db` | SQLite 数据库路径。 |
| `EXAM_SEED_CSV` | 项目目录下的 `questions.csv` | 首次初始化时导入的 CSV；空字符串表示从空题库开始。 |
| `EXAM_SECRET_FILE` | 数据库同目录的 `session.key` | 首次启动自动生成，妥善保存并避免提交。 |
| `SECRET_KEY` | 从会话密钥文件读取 | 显式设置后优先使用此值。 |
| `FLASK_DEBUG` | `0` | 设为 `1` 开启开发调试。 |

例如，在 macOS / Linux 上使用另一个端口：

```bash
PORT=8080 venv/bin/python app.py
```

## 题库与 CSV

仓库附带 **881 道原始题目**，包括 481 道单选和 400 道多选。其中 18 题缺少题干，1 题的答案引用了缺失选项，均保留并标为“待补全”；当前有 862 题可用于练习与组卷。

在网页中补全题目后即可参与练习。新系统也支持自行添加判断题和填空题。

CSV 使用 UTF-8 编码，可带 BOM。必需列为 `题号、题干、答案、题型`，可选列为 `A、B、C、D、E、难度、类别、解析`。导入页面提供模板下载。

```csv
题号,题干,A,B,C,D,E,答案,难度,题型,类别,解析
example-1,Python 文件的扩展名是什么？,.py,.js,,,,A,简单,单选题,编程,Python 源文件通常使用 .py 扩展名。
```

- **导入：**同题号更新，新题号新增；结构或格式错误时整批不写入，内容不完整的题目可作为待补全题导入。
- **导出：**导出当前筛选条件下的全部题目，使用 UTF-8 BOM，便于表格软件打开。
- **答案：**单选如 `B`，多选如 `ACD`，判断使用 `正确` / `错误`，填空填写完整文本。
- **删除：**移除题目及其收藏关联，已有答题记录和考试快照保留；新增题目不会复用这些历史记录中的题号。

## 项目结构

```text
EXAM-MASTER/
├── app.py               # 页面、登录、题库管理、练习、考试与统计
├── accounts.py          # 管理员创建命令、账号管理与权限检查
├── db.py                # SQLite、数据初始化、题目格式、判题与 CSV
├── templates/           # Jinja 页面与共享组件
├── static/              # 样式、导航、手机翻题、计时与草稿
├── tests/test_app.py    # 临时 SQLite 功能回归测试
├── docs/assets/         # Logo 与当前系统截图
├── questions.csv        # 原始题库
└── requirements.txt     # Python 运行依赖
```

本轮重构只覆盖网页，`ExamMasterAndroid/` 保留原样。设计来源见 [Open Design 说明](docs/open-design.md)，架构取舍与验证见 [重构说明](docs/superpowers/specs/2026-09-05-web-refactor-design.md)。

## 验证

```bash
venv/bin/python -m unittest discover -s tests -v
```

回归测试覆盖账号管理、权限检查、登录失效、题目管理、CSV 往返与回滚、四种题型、多用户记录、筛选续答、收藏、考试快照、重复提交和旧数据库升级。

浏览器已检查 360、390、430px 手机宽度及桌面布局，走通收藏、草稿恢复、逐题考试与到期自动交卷。手机尺寸模拟通过，iOS / Android 真机的软键盘与握持手感仍需实测。详见 [手机适配记录](docs/superpowers/plans/2026-09-05-mobile-ergonomics.md)。

## Star History

如果这个项目对你有帮助，欢迎在 [GitHub](https://github.com/CiE-XinYuChen/EXAM-MASTER) 点亮一颗 Star。

<a href="https://www.star-history.com/?repos=CiE-XinYuChen%2FEXAM-MASTER&amp;type=date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=CiE-XinYuChen/EXAM-MASTER&amp;type=Date&amp;theme=dark">
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=CiE-XinYuChen/EXAM-MASTER&amp;type=Date">
    <img alt="EXAM-MASTER 的 GitHub Star History 趋势图" src="https://api.star-history.com/svg?repos=CiE-XinYuChen/EXAM-MASTER&amp;type=Date" width="800">
  </picture>
</a>

图表由 [Star History](https://www.star-history.com/blog/how-to-use-github-star-history/) 提供，随服务刷新并适配明暗主题；点击图表可查看完整趋势。

## 许可证

[MIT License](LICENSE) · Copyright © 2024 Shayne Chen
