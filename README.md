# teach-yourself-anything

English | [简体中文](README.zh-CN.md)

> **Teach yourself anything.** Tell Claude Code what you want to learn — get back a structured roadmap with real resources, self-test checkpoints, and **one HTML file you can send to a friend**.

![screenshots](https://cdn.jsdelivr.net/gh/zhouliang5266/teach-yourself-anything@main/docs/screenshot-desktop.png)

*Phone view — same file, no app, no account:*

![phone](https://cdn.jsdelivr.net/gh/zhouliang5266/teach-yourself-anything@main/docs/screenshot-phone.png)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Made for Claude Code](https://img.shields.io/badge/made%20for-Claude%20Code-blueviolet)](https://claude.com/claude-code)
[![No dependencies](https://img.shields.io/badge/runtime%20deps-none-success)](#render-only-no-claude-needed)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](#contributing)

---

## Why

Every "AI learning" tool locks your roadmap behind an account. roadmap.sh is great but fixed. You already pay for an AI assistant — **it can build the roadmap, and the output should be a file you own.**

`teach-yourself-anything` is a [Claude Code](https://claude.com/claude-code) skill that:

1. asks 3 quick questions (level / goal / time),
2. designs a dependency-ordered path,
3. **searches the live web** for real videos, docs, books and repos — each with a one-line "why",
4. adds a self-test quiz per step,
5. renders **one self-contained HTML** — offline, phone-friendly, printable, shareable by sending a single attachment.

## Install

```bash
git clone https://github.com/zhouliang5266/teach-yourself-anything ~/.claude/skills/teach-yourself-anything
```

That's it. In Claude Code, just say:

> 帮我把强电二次回路识图做个学习路线 / plan me a roadmap to learn Rust

## Render only (no Claude needed)

Already have a `roadmap.json`? Render with plain Python 3.8+, zero packages:

```bash
python scripts/render.py examples/demo-cn.json -o roadmap.html
```

## What's inside the HTML

| Feature | How it works |
|---|---|
| ✅ per-step **self-test quiz** | questions generated with answers hidden behind a button |
| 🔄 **alternates** | each step ships an alternate resource set |
| ✏️ **notes** | per-step notebook, auto-saved locally |
| ➕ **add resources** | local form, merged into the step |
| 👍👎 **feedback** | mark what worked, right on the resource |
| 📊 **progress bar** | mark steps done, track completion |
| ⬇⬆ **export / import progress** | move your progress between machines as a tiny JSON |

All interactivity is plain `localStorage` — **no backend, no account, no tracking.**

## Schema

The contract between the AI and the renderer is a single JSON file — see [`references/roadmap-schema.md`](references/roadmap-schema.md). Any language, any tool, any renderer.

## Roadmap

- [x] skill: generate + render + interactive HTML
- [ ] GitHub Pages live demo
- [ ] more example roadmaps (welcome PRs!)
- [ ] standalone web version (BYO API key)

## Contributing

Real generated roadmaps make the best PRs: generate one for a topic you know, sanity-check every link, and drop the JSON+HTML in `examples/`.

## License

MIT.
