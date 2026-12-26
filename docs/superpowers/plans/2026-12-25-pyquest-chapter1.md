# PyQuest 第一章样板 Implementation Plan

> **状态说明（2026-12-26）：本文件是阶段一（第一章 10 关样板）的历史实施记录。当前项目已扩展为 10 章 100 关完整版；最新状态见 [设计说明](../specs/2026-12-25-pyquest-design.md)。**

> **For agentic workers:** REQUIRED SUB-SKILL: use executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax.

**Goal:** 交付一个可离线运行的 PyQuest 第一章样板：10 个可真实运行、自动判题的 Python 关卡，以及完整的关卡地图、编辑器、提示、星级与进度保存体验。

**Architecture:** 纯静态站点（HTML + CSS + 原生 ES Modules）。Python 由本地打包的 Pyodide 在 Web Worker 中执行；内容由 Python 作者脚本生成 `data/levels.json`；判题逻辑在 `js/judge_harness.py`，浏览器 Worker 与 Node 自动验证共用。进度保存在 localStorage。

**Tech Stack:** HTML5 / CSS / JavaScript (ES2022 modules), Pyodide 0.29.5 (Python 3.13.2), marked 16.4.2, Node.js 24（验证脚本）, Python 3.12（内容生成与本地服务器）。

**Spec:** `docs/superpowers/specs/2026-12-25-pyquest-design.md`

**说明:** 当前环境没有 git，因此计划里不包含 commit 步骤；改用每步的验证命令与浏览器测试作为关卡。

## Global Constraints

- 阶段一范围：只交付第 1 章 10 关；第 2–10 章在首页显示「即将开放」，不伪造关卡内容。
- 运行时零外网请求：Pyodide、marked 全部本地加载，不引用任何 CDN 或网络字体。
- 每关必须有：`title`、`lesson`、`task`、`starterCode`、`solution`、恰好 3 条 `hints`、至少 1 条 `tests`、`needsInput` 布尔值。
- 判题输出规范化：统一换行、去除每行尾随空白与首尾空行、保留缩进与内部空行。
- 所有用户代码执行在 Worker 中；运行 6 秒、提交 12 秒超时，超时后重建 Worker。
- 视觉：白色系主题（白色卡片、蓝色主操作 `#2563EB`、琥珀色强调 `#D97706`），不使用网络字体。
- 浏览器支持：当前 Chrome / Edge；直接以 `file://` 打开时显示中文指引。
- 不引入前端构建工具；数据由 `tools/build_content.py` 生成。

## Review Focus

- 用户代码语法错误时：界面应显示带行号的错误，而不是崩溃或空白输出。
- 用户代码包含死循环时：6 秒后返回明确超时提示，下一次运行仍正常。
- 输出带尾随空格或不同换行符时：判题应按规范判定通过，不因格式差异误杀。
- 已通关关卡刷新页面后：代码草稿、星级、已看提示、下一关解锁状态必须保持一致。
- 自由模式关闭后：只完成第 1 关时第 3 关仍应锁定，不能因为曾被自由模式打开而永久解锁。
- 移动端 390px 宽：关卡地图抽屉、编辑器与操作按钮可正常打开和点击。

---

### Task 1: 判题核心（Python harness）

**Files:**
- Create: `js/judge_harness.py`
- Test: `tests/test_harness.py`

**Interfaces:**
- Produces Python 函数 `judge_run(code: str, stdin_text: str) -> dict`，返回 `{status, stdout, error, durationMs}`。
- Produces Python 函数 `judge_submit(code: str, tests: list[dict]) -> dict`，返回 `{status, passed, total, durationMs, tests: [{name, passed, expected, actual, error, input}]}`。
- `js/pyworker.js` 与 Node 验证脚本通过把这两个函数包装进 `judge_request(json_payload) -> json_result` 调用。

- [ ] **Step 1: 写失败测试** `tests/test_harness.py`，用 Python 直接导入 `js/judge_harness.py`，覆盖：
  - `print(1+2)` 运行输出 `3`；
  - `int(input()) + 1` 输入 `"41"` 输出 `42`；
  - 尾随空格与 `\r\n` 被规范化；
  - 语法错误返回 `status == "error"` 且 `error` 含 `SyntaxError` 与行号；
  - `assert` 测试能区分通过/失败；
  - 示例测试用例：
    ```python
    code = "a = int(input())\nb = int(input())\nprint(a + b)\n"
    tests = [
        {"name": "普通", "input": "2\n3\n", "expected": "5"},
        {"name": "大数", "input": "10\n20\n", "expected": "30"},
        {"name": "变量", "assertion": "assert a == int(input_value) if False else True"},
    ]
    ```
    第三条仅用于验证 assertion 执行（实际内容在实现后调整，见 Step 3）。
- [ ] **Step 2: 运行测试** `python tests/test_harness.py`，期望因模块/函数不存在而失败。
- [ ] **Step 3: 实现 harness**：
  - `_normalize_output(text)`：`replace('\r\n','\n').replace('\r','\n')`，逐行 `rstrip()`，去掉首尾空行。
  - 每条测试新建 `namespace = {'__name__': '__main__'}`；用 `sys.stdin = StringIO(input)`，并临时替换 `builtins.input`，实现 `input(prompt='')`：若 `prompt` 非空写入当前 stdout；读取失败抛 `EOFError`。
  - 捕获 stdout 与异常；异常栈只保留 `filename == '<solution>'`（断言失败时也保留 `<tests>`）的帧；语法错误用 `SyntaxError` 的格式化输出。
  - 每个测试独立执行；某条异常不影响其余测试继续运行。
  - 测试 `expected` 与 `assertion` 同时存在时两者都检查。
  - 返回结构见 Interfaces，所有 JSON 可序列化。
- [ ] **Step 4: 运行测试** `python tests/test_harness.py`，全部 PASS。
- [ ] **Step 5: 将 harness 也包装为 `judge_request` JSON 入口**（必要时加在同一文件，用 `if __name__` 不执行任何东西）。

### Task 2: 第一章内容与构建验证

**Files:**
- Create: `content/chapters.py`（10 章元数据）
- Create: `content/chapter01.py`（10 关）
- Create: `tools/build_content.py`
- Create: `data/levels.json`
- Create: `tools/verify_levels.js`
- Test: `tests/verify_levels.test`（由 `verify_levels.js` 承担）

**Interfaces:**
- `content/chapters.py` 导出 `CHAPTERS: list[dict]`；每项字段 `id, title, subtitle, description, color, accent, totalLevels`。
- `content/chapter01.py` 导出 `LEVELS: list[dict]`，字段见设计文档 §6.3；`hints` 长度必须为 3。
- `tools/build_content.py` 生成 `data/levels.json`，结构 `{meta, chapters, levels}`；`meta = {version, phase, chapterCount, availableLevels, title}`。
- `tools/verify_levels.js`：读取 JSON + Pyodide + `js/judge_harness.py`，对所有关卡依次检查 schema、hints 数量、`tests.length >= 1`、`solution` 全测试通过，并额外把参考答案改成错误代码确认被判失败。退出码非 0 表示失败。

- [ ] **Step 1: 写内容 schema 与 10 关文案**：
  1. 第一行代码；2. 让程序说三行话；3. 变量：给数据贴标签；4. 四种基本类型；5. 和程序对话；6. 类型转换；7. 算术运算；8. 漂亮的输出；9. 综合：个人名片；10. 挑战：长方形计算器。
  - 知识点依次覆盖：print/字符串、多行输出/注释、变量、str/int/float/bool/type()、input、int()/float()、`+ - * / // % **`、f-string、综合输入输出、综合计算。
  - 有输入的关卡在 lesson 与 task 明确提醒「不要给 input() 加提示语」。
  - 每关 3 条不同层级的提示和一份可运行参考答案。
  - 任务与输出格式要具体到空格、标点、大小写。
- [ ] **Step 2: 实现构建脚本**：校验字段完整、ID/顺序正确、提示数为 3、测试结构合法，写出 `data/levels.json`（UTF-8、`ensure_ascii=False`），打印摘要。
- [ ] **Step 3: 实现 Node 验证脚本**：加载 Pyodide（`vendor/pyodide/pyodide.js`，`indexURL` 为 vendor 目录），加载 `js/judge_harness.py`，对每关所有测试验证参考答案；然后执行「错误代码」必须失败；最后打印 `10/10 levels OK`。
- [ ] **Step 4: 运行验证**：`python tools/build_content.py && node tools/verify_levels.js`，期望全部通过并退出 0。

### Task 3: 存储、规则与引擎客户端

**Files:**
- Create: `js/store.mjs`
- Create: `js/engine.mjs`
- Test: `tests/store.test.mjs`（Node，使用内存存储对象，不依赖浏览器）

**Interfaces:**
- `store.mjs` 导出：
  - `class ProgressStore { constructor(storage, key='pyquest.v2'); getLevel(id); updateLevel(id, patch); setCode(id, code); markHint(id, index); markSolutionSeen(id); recordSubmit(id, {passed, stars, attempts}); reset(); getSnapshot(); }`
  - `rateStars({hintsRevealed, solutionSeen, failedSubmits, passed}) -> 1|2|3`
  - `xpForLevel(level) -> 10 + stars*5`（仅 completed 关卡计入）
  - `getUnlockedIds(levels, snapshot) -> Set<number>`（按顺序解锁；freeMode 时全部）
  - 初始数据层级 `{version:1, freeMode:false, levels:{}}`；level 记录 `{completed, stars, code, hintsRevealed, solutionSeen, failedSubmits, draftSavedAt}`。
- `engine.mjs` 导出 `class Engine`：
  - `constructor({workerUrl, timeoutRun=6000, timeoutSubmit=12000, onStateChange})`
  - `async start()`：创建 Worker 并等待 `{type:'ready'}`；失败抛错。
  - `async run(code, input)`、`async submit(code, tests)`：请求 id 自增，带超时；超时终止 Worker、拒绝 `Error('timeout')`、自动重新 `start`；Worker `onerror` 同样清理并拒绝。
  - `get status()`：`idle | loading | ready | error | restarting`。

- [ ] **Step 1: 写 Store 测试**：星级规则、XP 只在完成时计算、按顺序解锁、自由模式关闭后恢复锁定、保存重置、未知关卡容错。
- [ ] **Step 2: 实现 store.mjs**，运行 `node tests/store.test.mjs`，全部通过。
- [ ] **Step 3: 实现 engine.mjs**（Worker 消息格式见设计文档 §6.4；结果解析为 `{ok,...}`；提供 `dispose()`）。
- [ ] **Step 4: 用临时 Worker mock 测试超时/重启路径**（可用 Node 的 `worker_threads` 或直接逻辑注入测试，确保 6 秒超时后拒绝并能再次启动）。若 Node 环境无法加载浏览器 Worker，至少通过 `tests/engine_fake.test.mjs` 验证请求超时状态机。

### Task 4: Worker + Pyodide 集成

**Files:**
- Create: `js/pyworker.js`
- Test: `tests/worker_smoke.mjs`（Node 侧复用 harness 验证同协议）

**Interfaces:**
- Worker 启动时 `importScripts('../vendor/pyodide/pyodide.js')`，`await loadPyodide({indexURL: '../vendor/pyodide/'})`，`await fetch` 读取并执行 `judge_harness.py`，发出 `{type:'ready', version}`。
- 收到 `{id, type, code, input?, tests?}`：调用 `judge_request`，返回 `{id, ok:true, result}`；异常返回 `{id, ok:false, error}`。

- [ ] **Step 1: 实现 `pyworker.js`**，确保路径相对 Worker 自身，用 `new URL('../vendor/pyodide/', self.location.href).href`。
- [ ] **Step 2: 本地用 Node 加载同一 harness + 同一请求结构** 运行一条 run 和一条 submit（tests/worker_smoke.mjs），确认结果字段与界面约定一致。
- [ ] **Step 3: 在浏览器中确认 Worker 成功就绪**（Task 7 统一测试）。

### Task 5: 首页、设计系统与关卡路线图

**Files:**
- Create: `index.html`
- Create: `css/styles.css`
- Create: `assets/favicon.svg`
- Create: `js/app.mjs`（此任务先实现首页与路由骨架，后续任务扩展关卡页）

**Interfaces:**
- `index.html`：加载 marked、引入 `js/app.mjs`（`type="module"`）；结构包含 `#view`、顶栏、`<dialog id="help-dialog">`。
- `app.mjs`：`boot()` 加载 `data/levels.json`，根据 `location.hash` 渲染首页或关卡页；`renderHome()` 输出英雄区、进度摘要、10 章路线图（仅第 1 章可进入，其余「即将开放」）；`navigateToLevel(id)` / `handleRoute()` 负责跳转。
- 首页元素 `data-action="start"`、`data-action="continue"`、`data-action="open-help"`、`data-chapter="1"`。

- [ ] **Step 1: 搭 HTML 壳与视觉基础**：字体栈、颜色变量、背景网格/光晕、顶部栏、响应式容器、按钮、卡片、章节卡、进度环。
- [ ] **Step 2: 实现首页与英雄区**，数据从 `metadata` 和 `chapters` 读取；开始按钮跳转当前应闯关卡。
- [ ] **Step 3: 实现帮助弹窗骨架**（快捷键、星级规则、自由模式、重置入口占位）。
- [ ] **Step 4: 浏览器截图检查 1440×900 与 390×844**，修正明显布局问题。

### Task 6: 关卡页与编辑器、提示、答案

**Files:**
- Modify: `js/app.mjs`
- Create: `js/editor.mjs`
- Modify: `css/styles.css`
- Test: 浏览器人工/自动化检查（Task 7）

**Interfaces:**
- `editor.mjs` 导出 `class CodeEditor { constructor(root, {onChange, onRun, onSubmit}); setValue(code); getValue(); focus(); resetScroll(); }`，根节点包含 `textarea.editor-input`、高亮层 `pre.editor-highlight`、行号列 `pre.editor-gutter`。
- 关卡页 DOM 约定：
  - 关卡地图：`.level-map`、`[data-level-id]`、`.is-locked`、`.is-current`、`.is-complete`。
  - 侧栏自由模式：`#free-mode` checkbox。
  - 内容：`#lesson-content`、`#task-content`、`#hints-panel`（提示与答案区域，按钮 `data-hint-index`）。
  - 工作区：`#editor-root .code-editor`、`textarea.editor-input`、`#sample-input`（仅 needsInput 显示）、`#btn-run`、`#btn-submit`、`[data-action="reset-code"]`、`#console-output`、`#test-results`。
- 交互流程：
  - 「运行」→ `engine.run(code, sampleInput)`，控制台显示 stdout 或错误。
  - 「提交」→ `engine.submit(code, tests)`；失败展示每条测试的期望/实际/错误；全部通过调用 `recordSubmit`、更新侧栏/顶部、弹出成功弹窗并解锁下一关。
  - 提示按钮逐级显示；查看提示立即保存。
  - 「查看参考答案」→ 确认弹窗 → 显示 `solution` 并保存 `solutionSeen`。
  - 重置代码需确认；输入框有输入时可编辑 sample input。
- 编辑器细节：Tab 插入 4 空格；Enter 继承缩进并支持 `:` 后自动 +4；`Ctrl/Cmd+Enter` 运行、`Ctrl/Cmd+Shift+Enter` 提交；高亮层与输入层字符对齐；自动保存 code（防抖 300ms）；不换行并同步水平滚动。

- [ ] **Step 1: 实现 `editor.mjs`** 与基础样式；用一小段 Python 验证高亮、Tab、Enter 缩进、滚动同步。
- [ ] **Step 2: 实现关卡页布局与关卡地图渲染**；锁定/当前/完成状态；自由模式开关。
- [ ] **Step 3: 接入运行/提交**，显示测试结果与错误；提交失败不清空代码。
- [ ] **Step 4: 实现提示逐级展开、答案确认、重置代码、样例输入切换、控制台状态。
- [ ] **Step 5: 实现成功弹窗与下一关跳转**；第 10 关完成后展示章节完成与返回首页。

### Task 7: 首页数据、进度、帮助与启动文件

**Files:**
- Modify: `js/app.mjs`, `css/styles.css`
- Create: `start.bat`, `start.sh`, `启动网页.bat`, `tools/serve.py`, `tools/serve.mjs`
- Create: `README.md`, `使用说明.md`

**Interfaces:**
- 首页进度摘要（总进度 x/10、XP、星星）和「继续第 N 关」按钮根据 store 实时更新。
- 帮助弹窗：玩法说明、星级规则、快捷键、自由模式说明、重置进度（二次确认）。
- `serve.py` CLI：`python tools/serve.py [--port 8765] [--no-open]`；自动找可用端口、设置 MIME、打开浏览器。
- `serve.mjs` 等价 Node 版本。
- `启动网页.bat`：尝试 `py -3` → `python` → `node`，找不到时给出中文提示。

- [ ] **Step 1: 接入首页进度与继续逻辑**；重置进度后回到首页初始状态。
- [ ] **Step 2: 补全帮助弹窗内容与重置确认**；引擎错误提示与重试按钮。
- [ ] **Step 3: 实现两套本地服务器与启动脚本**；测试 `serve.py --no-open` 能返回 `index.html`、`.wasm` 的 Content-Type 为 `application/wasm`。
- [ ] **Step 4: 写 README 与使用说明**，包括启动、目录、规则、如何添加后续章节、验证命令、许可证说明。
- [ ] **Step 5: file:// 指引**：在 `index.html` 内直接检测并显示中文提示（不依赖模块加载）。

### Task 8: 全量验证与浏览器端到端测试

**Files:**
- Create: `tests/e2e.mjs`（若使用 Playwright 则可放项目外；否则用 Chrome DevTools Protocol 脚本）
- Modify: 修复测试中发现的问题

- [ ] **Step 1:** `python tools/build_content.py`，确认 10 关构建成功。
- [ ] **Step 2:** `node tools/verify_levels.js`，确认 10/10 通过，错误代码被拒绝。
- [ ] **Step 3:** `python tests/test_harness.py`、`node --test tests/store.test.mjs` 全部通过。
- [ ] **Step 4:** 启动 `tools/serve.py`，用浏览器（Chrome）自动化验证：
  - 首页无控制台错误，引擎状态变为就绪，网络请求全部本地；
  - 解锁状态初始只允许第 1 关；自由模式可解锁全部，关闭后恢复；
  - 第 1 关错误提交失败，提示逐级出现，参考答案需确认，正确提交后成功弹窗，星级/XP 更新；
  - 关闭弹窗后第 2 关解锁，刷新页面进度/代码保留；
  - 第 1 关用 `int(input())` 类代码测试运行输出；第 5 关输入样例运行；
  - 死循环代码触发超时并恢复；
  - 390×844 下打开关卡地图抽屉、滚动与按钮可操作。
- [ ] **Step 5:** 对 1440×900 首页与关卡页截图做视觉检查，修正间距/对齐/配色问题后复测。
- [ ] **Step 6:** 输出最终交付说明（已交付内容、已知限制、下一步）。

## Self-Review

- Spec 覆盖：10 关内容、真实判题、提示/答案、星级/XP/解锁、离线、启动脚本、file:// 指引、响应式、测试均有对应任务。
- 设计接口：Store 与 Engine 的字段/方法在 Task 3 定义，Task 4 Worker 协议与设计文档一致，Task 6 直接使用。
- 超时恢复、`file://` 指引、移动端抽屉、自由模式切换后的重新锁定、输出规范化均落到具体测试。
- 阶段二（其余 90 关）不在本次计划内，首页以「即将开放」呈现，符合用户选择的样板范围。
