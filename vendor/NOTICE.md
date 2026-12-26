# 第三方组件声明

PyQuest 运行时不需要联网；下列开源组件已复制到 `vendor/` 中随项目一起提供。

## Pyodide 0.29.5

- 文件：`vendor/pyodide/`（`pyodide.js`、`pyodide.mjs`、`pyodide.asm.js`、`pyodide.asm.wasm`、`python_stdlib.zip`、`pyodide-lock.json` 等）
- 用途：在浏览器 Web Worker 中运行真实的 Python 3.13 解释器。
- 许可证：Mozilla Public License 2.0（MPL-2.0），全文见 `vendor/pyodide/LICENSE`。
- 来源：<https://www.npmjs.com/package/pyodide/v/0.29.5>、<https://github.com/pyodide/pyodide>
- 修改：未修改，仅从 npm 包中原样提取运行时文件用于离线加载。

## marked 16.4.2

- 文件：`vendor/marked/marked.umd.js`、`vendor/marked/LICENSE.md`
- 用途：把关卡中的 Markdown 知识卡和提示渲染为 HTML。
- 许可证：MIT，全文见 `vendor/marked/LICENSE.md`。
- 来源：<https://www.npmjs.com/package/marked/v/16.4.2>
- 修改：未修改。

## 字体与图标

- 页面只使用操作系统自带字体，不加载网络字体。
- 图标使用内联 SVG / Unicode 字符，无额外图标库。
