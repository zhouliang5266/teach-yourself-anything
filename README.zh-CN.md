# teach-yourself-anything

> **把任何东西自学明白。** 告诉 Claude Code 你想学什么——还你一条结构化学习路线：真实资源、自测关卡、**一个 HTML 文件发给朋友就能看**。

English | [简体中文](README.zh-CN.md)

![screenshots](https://cdn.jsdelivr.net/gh/zhouliang5266/teach-yourself-anything@main/docs/screenshot-desktop.png)

*手机视图——同一个文件，无需 App、无需账号：*

![phone](https://cdn.jsdelivr.net/gh/zhouliang5266/teach-yourself-anything@main/docs/screenshot-phone.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Made for Claude Code](https://img.shields.io/badge/made%20for-Claude%20Code-blueviolet)](https://claude.com/claude-code)
[![No dependencies](https://img.shields.io/badge/runtime%20deps-none-success)](#只渲染不需要-claude)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](参与贡献)

---

## 为什么做这个

市面上的"AI 学习"工具都把你的路线图锁在账号后面；roadmap.sh 很好但路线是固定的。你已经在为 AI 助手付费了——**它完全有能力帮你建路线，而且产出应该是一个归你自己所有的文件。**

`teach-yourself-anything` 是一个 [Claude Code](https://claude.com/claude-code) skill，它会：

1. 问你 3 个快问（水平 / 目标 / 时间），
2. 设计一条按依赖顺序排列的路径，
3. **搜索实时网络**找真实视频、文档、书籍、开源项目——每条附一句"为什么选它"，
4. 给每个阶段配自测题，
5. 渲染**一个自包含 HTML**——离线可用、手机友好、可打印、发一个附件就能分享。

## 安装

```bash
git clone https://github.com/zhouliang5266/teach-yourself-anything ~/.claude/skills/teach-yourself-anything
```

装完即可。在 Claude Code 里直接说：

> 帮我把强电二次回路识图做个学习路线 / plan me a roadmap to learn Rust

## 只渲染（不需要 Claude）

已经有 `roadmap.json` 了？用纯 Python 3.8+ 渲染（零依赖包）：

```bash
python scripts/render.py examples/demo-cn.json -o roadmap.html
```

## HTML 里有什么

| 功能 | 实现方式 |
|---|---|
| ✅ 每阶段**自测题** | 题目预生成，答案藏在按钮后 |
| 🔄 **备选素材** | 每阶段附一批备选资源 |
| ✏️ **笔记** | 每阶段笔记本，本地自动保存 |
| ➕ **添加资源** | 本地表单，直接并入该阶段 |
| 👍👎 **反馈** | 在资源上直接标记效果 |
| 📊 **进度条** | 勾选完成阶段，跟踪完成度 |
| ⬇⬆ **导出/导入进度** | 一个小 JSON，跨设备迁移学习进度 |

全部交互基于原生 `localStorage`——**无后端、无账号、无追踪。**

## Schema

AI 与渲染器之间的契约只有一个 JSON 文件——见 [`references/roadmap-schema.md`](references/roadmap-schema.md)。任何语言、任何工具、任何渲染器都能接。

## 路线图

- [x] skill：生成 + 渲染 + 交互式 HTML
- [ ] GitHub Pages 在线演示
- [ ] 更多示例路线（欢迎 PR！）
- [ ] 独立 Web 版（自带 API key）

## 参与贡献

**真实生成的路线图是最好的 PR**：为你熟悉的领域生成一条路线，逐条检查每个链接有效，把 JSON+HTML 放进 `examples/` 提交。

## 许可

MIT。
