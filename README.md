# PyQuest · Python 百关闯关

> **完整版已开放**：10 章 × 10 关 = 100 关全部就绪。每关都从空白编辑器开始，知识卡只讲通用语法、不展示本题答案；真实 Python 运行、自动判题、三级提示、参考答案、星级、进度保存、章节切换、章节通关与百关通关均已完成。
>
> 面向学习者、老师和非技术使用者的简明手册见 **[使用说明.md](使用说明.md)**；想看每一关的标题和知识点，见 **[关卡总览](docs/levels-overview.md)**。

![PyQuest 首页](docs/screenshots/home.png)

## 完整版包含什么

- **100 个可真实运行的关卡**：10 章覆盖 `print`、变量、类型、`input`、运算符、条件、循环、字符串、列表、元组、字典、集合、函数、OOP、异常、模块、文件、生成器、装饰器与 JSON 综合项目。
- **每一关都从空白开始**：100 个关卡的起始代码全部为空，编辑器只显示占位提示；不再提供预填代码，真正从零编写。
- **知识卡不展示本题答案**：知识卡用与本关任务无关的小例子讲语法；本题的完整代码只放在需要确认后才能查看的「参考答案」里，解题线索放在提示里。
- **白色系界面**：白色卡片、浅色网格背景、蓝色主操作，琥珀色提示与星级强调；编辑器、终端卡片和控制台也统一为浅色。
- **浏览器内真实 Python**：本地打包 Pyodide 0.29.5（Python 3.13.2），无需联网、无需后端、代码不会上传到服务器。
- **完整的 100 关动线**：首页 10 章路线图、当前章节大卡、可切换章节的侧栏下拉、关卡地图、章节通关弹窗、百关通关总结、自由模式、星级/XP、自动保存、帮助与重置。
- **离线启动**：Windows 双击启动脚本；macOS / Linux 使用 `start.sh`；另附 Python、Node.js、PowerShell 三种本地服务器。
- **自动验证**：382 条关卡测试在打包的 Pyodide 运行时里全部通过；100 关也在真实 Chrome 中按顺序逐关提交通过。完整标题与知识点见 **[关卡总览](docs/levels-overview.md)**。

| 首页 | 关卡页 |
| --- | --- |
| ![首页](docs/screenshots/home.png) | ![关卡页](docs/screenshots/level.png) |

| 通关结算 | 移动端 |
| --- | --- |
| ![通关](docs/screenshots/success.png) | ![移动端](docs/screenshots/mobile-home.png) |

更多截图见 [`docs/screenshots/`](docs/screenshots/)。第 100 关全部通过后的「百关通关！」结算和全部完成后的首页见 [all-clear.png](docs/screenshots/all-clear.png) 与 [home-complete.png](docs/screenshots/home-complete.png)。

## 立即开始

### Windows（推荐）

1. 双击项目文件夹里的 **`启动网页.bat`**（或 `start.bat`）。
2. 脚本会自动启动本地服务器并打开浏览器。
3. 关闭命令行窗口，或在窗口中按 `Ctrl + C`，即可停止服务。

启动脚本会依次尝试：系统里的 Python 3 → 系统里的 Node.js → 本环境内置的运行时 → Windows 自带的 PowerShell。只要其中有一个可用，就能打开页面。

### macOS / Linux

```bash
cd pyquest
bash start.sh
```

### 手动启动

```bash
# 任选其一
python tools/serve.py
node tools/serve.mjs
powershell -NoProfile -ExecutionPolicy Bypass -File tools/serve.ps1   # 仅 Windows

# 不自动打开浏览器 / 指定端口
python tools/serve.py --port 9000 --no-open
```

浏览器地址默认是 `http://127.0.0.1:8765/`；如果端口被占用，服务器会自动顺延并打印实际地址。

> **不要直接双击 `index.html`。** 浏览器禁止从 `file://` 加载 WebAssembly 和 ES 模块，直接双击会看到一段中文设置指引；必须通过上面的本地 HTTP 服务访问。

## 快速验收路线

1. 双击 `启动网页.bat`，确认页面右上角显示 **Python 就绪**。
2. 首页会显示 10 章的路线图：当前推荐章节是一张大卡，其余章节是紧凑卡片；锁定的章节暂时不能进入。
3. 点击「开始第 1 关」。编辑器是空白的：直接点「提交判题」，应看到未通过，并同时显示期望输出与 `（无输出）`。
4. 点击「提示 1 / 2 / 3」逐级展开提示；点击「查看参考答案」并确认后，可看到本题代码。
5. 写入正确代码（输出 `PyQuest` 和带双引号的 `"Hello, Python!"` 两行）后提交：弹出通关弹窗，解锁第 2 关，顶部进度、星星和 XP 更新。
6. 刷新页面：代码草稿、星级和解锁状态仍然保留。
7. 打开左侧「自由模式」：全部 100 关都可预览；用侧栏的「切换章节」下拉框可以跳到其他章节。关闭自由模式后，未完成的关卡重新按顺序锁定。
8. 完成第一章的 10 关后，会看到「第一章通关！」弹窗，并解锁第二章「运算峡谷」；首页的当前章节大卡也会切到第二章。
9. 完成第 100 关后，会看到「百关通关！」弹窗，顶部进度为 `100/100`、星星 `300/300`、XP `2500`。
10. 帮助弹窗里可随时重置全部进度。

> 手动验收时不必真的把 100 关全部写一遍；完整 100 关的顺序通关由端到端测试自动验证。想快速浏览后续章节，打开自由模式后用章节下拉框切换即可。

## 玩法与规则

- **每关结构**：知识卡 → 任务（含样例）→ 编辑器 → 运行 / 提交 → 测试结果；左侧是本关所在的章节地图、自由模式和章节切换。
- **章节切换**：关卡页侧栏顶部的下拉框可以切换到已经解锁的章节；未解锁的章节显示「未解锁」且不可选。也可以通过首页的章节卡片进入任意已解锁章节。
- **知识卡不泄露答案**：知识卡只用与本关任务无关的例子讲清语法，不包含本题输出或可直接复制的答案；完整代码放在需要确认后才能查看的「参考答案」里，解题线索放在提示里。
- **运行**：用样例输入（可编辑）运行当前代码，查看输出或错误信息。
- **提交**：用隐藏测试逐条判题。失败时会列出每条测试的名称、输入、期望输出、实际输出或错误信息。
- **提示**：每关恰好 3 条，必须按顺序展开，不能跳过；已展开的提示会保存。
- **参考答案**：需要二次确认；查看后本次通关最高 1★，但不会降低历史最佳星级。
- **星级**：
  - 3★：未看提示、未看答案，且第一次提交就通过；
  - 2★：通过，且未看参考答案；
  - 1★：查看了参考答案后通过。
- **XP**：首次通过 10 XP，每颗星再加 5 XP；按历史最高星级计算，只升不降。每关最多 25 XP；完整 100 关满分 **2500 XP / 300★**。
- **解锁**：10 章按章节顺序解锁；一章全部完成后解锁下一章。自由模式只解锁显示，不写入完成进度，关闭后恢复正式解锁规则。
- **保存**：进度保存在浏览器 `localStorage`（键名 `pyquest.v2`），包括代码草稿、星级、已看提示、失败次数和自由模式；不涉及账号或网络。
- **快捷键**：`Ctrl/Cmd + Enter` 运行，`Ctrl/Cmd + Shift + Enter` 提交，`Tab` 插入 4 个空格，`Shift + Tab` 取消一级缩进，回车自动缩进。

## 课程地图

| 章 | 关卡 ID | 章节 | 主题 |
| --- | --- | --- | --- |
| 01 | 1–10 | 起点村 | 基础语法 |
| 02 | 11–20 | 运算峡谷 | 运算符与表达式 |
| 03 | 21–30 | 抉择岔路 | 条件判断 |
| 04 | 31–40 | 循环回廊 | 循环 |
| 05 | 41–50 | 字符森林 | 字符串 |
| 06 | 51–60 | 列表仓库 | 列表与元组 |
| 07 | 61–70 | 字典集市 | 字典与集合 |
| 08 | 71–80 | 函数工坊 | 函数 |
| 09 | 81–90 | 对象城堡 | 面向对象 |
| 10 | 91–100 | 星辰之巅 | 进阶与综合 |

完整 100 关的标题、难度、知识点和章节 ID 见 **[docs/levels-overview.md](docs/levels-overview.md)**。

### 第一章关卡

| 关 | 标题 | 核心知识 |
| --- | --- | --- |
| 01 | 第一行代码 | `print()`、字符串、引号处理（从空白编辑器开始） |
| 02 | 让程序说三行话 | 多行输出、注释 |
| 03 | 变量：给数据贴标签 | 变量赋值、字符串与整数 |
| 04 | 四种基本类型 | `str` / `int` / `float` / `bool`、`type()` |
| 05 | 和程序对话 | `input()`、字符串拼接 |
| 06 | 类型转换 | `int()`、`float()` |
| 07 | 算术运算 | `+ - * / // % **`、读入两个整数 |
| 08 | 漂亮的输出 | f-string |
| 09 | 综合：个人名片 | 输入 + 类型转换 + f-string + 计算 |
| 10 | 挑战：长方形计算器 | 综合运算与格式化输出 |

## 内容维护

关卡以 Python 源文件维护在 `content/` 下，改完重新生成 `data/levels.json` 即可：

- `content/chapter01.py` … `content/chapter10.py`：每章一个文件、10 关；全局 ID 连续。
- `content/_common.py`：第 2–10 章使用的 `L()` / `t()` / `a()` 编写辅助函数；`starterCode` 固定为空。
- `content/AUTHORING.md`：面向内容作者的完整规范（知识卡不泄露答案、提示、测试、进度约束等）。
- `content/chapters.py`：10 章的标题、主题、描述与配色。

当前构建会强制检查：

- 每章必须正好 10 关，全局 ID 与章节内顺序连续；
- 每关的 `starterCode` 必须为空；
- 每关必须有恰好 3 条提示、至少 1 条测试，输入关卡的每条测试都必须提供输入；
- 知识卡不得包含完整参考答案正文；
- 同一关内测试名称不能重复。

作者可用下面的命令单独验证自己负责的章节（不需要其他章节已完成，也不会修改 `data/levels.json`）：

```bash
python tools/check_chapter.py 2 3 4
```

修改内容后，在项目根目录运行：

```bash
python tools/build_content.py       # 校验并生成 data/levels.json
node tools/verify_levels.js         # 在打包的 Pyodide 中验证参考答案
python tools/build_levels_overview.py  # 重新生成 docs/levels-overview.md
```

`tools/review_knowledge_cards.py` 是一个启发式人工复查工具，用来找出知识卡中与参考答案逐行相同的代码或完整期望输出；它不替代编写规范中“知识卡不展示本题答案”的人工判断。

## 目录结构

```text
pyquest/
├─ index.html                 单页应用入口
├─ 启动网页.bat / start.bat   Windows 一键启动
├─ start.sh                   macOS / Linux 启动
├─ css/styles.css             设计系统与响应式样式
├─ js/
│  ├─ app.mjs                 路由、视图、交互、章节切换与游戏流程
│  ├─ store.mjs               进度、星级、XP、解锁规则
│  ├─ engine.mjs              Worker 客户端（超时、重启、请求 id）
│  ├─ editor.mjs              轻量 Python 编辑器与语法高亮
│  ├─ pyworker.js             Pyodide Web Worker
│  └─ judge_harness.py        判题核心（浏览器与 Node 验证共用）
├─ content/
│  ├─ chapters.py             10 章元数据
│  ├─ chapter01.py … chapter10.py   10 章 × 10 关的作者源文件
│  ├─ _common.py              第 2–10 章的关卡编写辅助函数
│  └─ AUTHORING.md            内容作者规范
├─ data/levels.json           构建后的关卡数据（由脚本生成）
├─ vendor/
│  ├─ pyodide/                离线 Pyodide 0.29.5 运行时（含 LICENSE）
│  ├─ marked/                 离线 marked 16.4.2（含 LICENSE）
│  └─ NOTICE.md               第三方组件声明
├─ tools/
│  ├─ build_content.py        校验并生成 data/levels.json
│  ├─ check_chapter.py        单章验证（参考答案执行）
│  ├─ review_knowledge_cards.py  知识卡答案泄露启发式复查
│  ├─ build_levels_overview.py   生成 docs/levels-overview.md
│  ├─ verify_levels.js        在真实 Pyodide 中验证所有关卡答案
│  └─ serve.py / serve.mjs / serve.ps1   本地静态服务器
├─ tests/
│  ├─ test_harness.py         判题器单元测试
│  ├─ store.test.mjs          进度/星级/解锁规则测试
│  ├─ engine.test.mjs         引擎超时/重启状态机测试
│  ├─ editor.test.mjs         语法高亮与转义测试
│  └─ browser_e2e.cjs         真实 Chrome 端到端测试（Playwright）
├─ docs/
│  ├─ levels-overview.md      100 关标题与知识点总览
│  ├─ screenshots/            界面截图
│  └─ superpowers/            设计说明与实施计划
├─ package.json               可选开发测试脚本
├─ README.md                  本文件
└─ 使用说明.md                 面向使用者的简明手册
```

## 验证与测试

所有命令在项目根目录执行（Windows 上请使用实际的 Python 命令，例如 `py -3`）：

```bash
# 1. 重新生成关卡数据
python tools/build_content.py

# 2. 在打包的 Pyodide（Python 3.13.2）中验证全部参考答案与错误答案
node tools/verify_levels.js

# 3. 判题逻辑单元测试（26 个）
python tests/test_harness.py

# 4. 前端逻辑单元测试
node tests/store.test.mjs      # 24 个
node tests/engine.test.mjs     # 14 个
node tests/editor.test.mjs     # 7 个

# 5. 新章节单章执行检查（可选）
python tools/check_chapter.py 2 3 4 5 6 7 8 9 10

# 6. 端到端测试（需要先启动本地服务器，且安装 Playwright）
npm install
node tests/browser_e2e.cjs
```

当前数据：**100 关，10 章，382 条测试**；参考答案在 Pyodide 中 100/100 通过，端到端测试在真实 Chrome 中按顺序完成全部 100 关。单元测试 26 + 24 + 14 + 7 全部通过。

端到端测试覆盖：

- 首页 10 章路线图、初始锁定状态、章节卡片与当前推荐章节；
- 第 1 关从空白编辑器开始、运行、错误提交、提示逐级展开、通关弹窗、下一关解锁；
- 查看参考答案前确认、1★ 限制、重复通过不加 XP、重置代码；
- 锁定关卡点击、自由模式开关与重新锁定、章节下拉框跨章节切换；
- 输入关卡样例运行、无限循环 6 秒超时与 Worker 重启恢复；
- 刷新后进度/解锁状态/代码草稿保留；
- 帮助弹窗、重置进度；
- 全部 100 关在真实浏览器 Pyodide 中按顺序提交通过，并检查第 10、20、…、90 关的章节通关弹窗和最后的「百关通关！」；
- 390×844 移动端：无横向溢出、侧栏抽屉、首次通过、弹窗与帮助面板适配；
- 直接以 `file://` 打开时显示设置指引；
- 无外部网络请求、无控制台错误。

`tests/browser_e2e.cjs` 默认使用本机已安装的 Chrome（`PLAYWRIGHT_CHANNEL=chrome`）；可设置 `CHROME_PATH` 指向其他 Chrome/Edge 可执行文件，或设置 `PYQUEST_URL` 指向测试服务器。

> `package.json` 中的 `build`、`verify` 等脚本只是便捷命令；它们不是运行网站所必需的。

## 技术说明

- **判题隔离**：每条测试在全新的命名空间中执行；`input()` 被替换为测试输入流；异常栈只保留 `<solution>` / `<tests>` 帧，给出用户代码行号。
- **输出比较**：统一换行符、去掉每行尾随空白与首尾空行后比较；保留缩进与内部空行，避免因尾随空格误判。
- **超时**：单次运行 6 秒、单次提交 12 秒；超时后终止并重建 Worker，页面不会卡死。
- **自定义编辑器**：透明 textarea + 高亮层 + 行号，无第三方编辑器依赖；代码、草稿自动保存。
- **章节与进度**：10 章共用一套 `store` 解锁规则；章节下拉框和首页章节卡片都读取同一份解锁状态与进度。当前章节大卡会跟随第一个未完成关卡移动。
- **离线**：不加载 CDN、网络字体或统计脚本；所有请求都在本地。
- **浏览器**：主要在 Windows + Chrome 158 / Node 24.21 / Python 3.12 上验证；现代 Chrome / Edge 可用。Firefox、Safari 未做端到端回归。

## 已知限制与下一步

- 代码在浏览器里运行，不支持安装 numpy、pandas 等第三方库，也不支持访问本地磁盘（Pyodide 虚拟文件系统除外）。
- 没有账号、云同步、排行榜或服务端判题；学习进度绑定当前浏览器。
- 输入关卡约定 `input()` 不加提示语，否则提示语会进入输出导致判题不一致（关卡说明中有明确提示）。
- 前几章出现非数字输入时仍可能直接报 `ValueError`；异常处理要到第 10 章才系统学习，这是刻意的教学顺序。
- 全站界面与关卡内容目前只提供中文。
- 后续可扩展方向：导入/导出学习进度、错题复习模式、随机抽题练习、更多综合项目（如命令行工具/数据处理）、教师演示用的题目预览与讲评辅助等。

## 许可与第三方组件

- 本项目自写代码由项目所有者自行决定使用方式；仓库中未附独立开源许可。
- 运行时包含 Pyodide 0.29.5（MPL-2.0）和 marked 16.4.2（MIT）；详见 [`vendor/NOTICE.md`](vendor/NOTICE.md)、[`vendor/pyodide/LICENSE`](vendor/pyodide/LICENSE) 与 [`vendor/marked/LICENSE.md`](vendor/marked/LICENSE.md)。
