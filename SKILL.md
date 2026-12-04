---
name: teach-yourself-anything
description: Generate a personalized, step-by-step learning roadmap for any topic — with real curated resources, self-check checkpoints, and a shareable single-file HTML that reads great on phones. Use when the user asks to plan learning, build a study path, master a subject, or teach themselves anything.
---

# Teach Yourself Anything (roadmap)

Turn "I want to learn X" into a structured, resource-backed learning roadmap — delivered as one self-contained HTML file the user can keep, print, or share with anyone.

## When to trigger

- "帮我规划学习 X" / "我想学会 X" / "学习路线"
- "Plan a learning path for X" / "Help me master X"
- Building an onboarding/study curriculum for a teammate

## Workflow (5 phases)

### Phase 1 — Interview the learner

Ask (at most 4 questions, unless already answered):
1. Current level (total beginner / some background / practitioner)
2. Goal (job-ready? hobby? specific project?)
3. Time budget (hours per week; deadline?)
4. Preferred resource types (video / articles / books / hands-on repos)

Skip questions the user already answered in their request.

### Phase 2 — Design the path (no tools needed, your knowledge first)

Structure the topic into 4-8 sequential **steps**. For each step:
- `title`: what this stage is (verb-first, e.g. "电工基础与符号入门")
- `concepts`: 3-6 bullet concepts to grasp (plain text, newline-separated)
- `checkpoint`: a concrete "you can move on when..." test (verifiable by self)
- `kind_hint`: dominant resource type for this step (`video` | `article` | `book` | `doc` | `repo`)
- `queries`: 2-3 search queries (localized to the learner's language) to find resources

Order steps from foundation to mastery. Prefer depth-then-breadth; never put an advanced step before its prerequisite.

### Phase 3 — Find real resources (two batches + quiz per step)

For each step, run the `queries` with your web search tool:
- **Batch 0 (`resources`)**: 2-4 primary picks — the best fit for THIS step
- **Batch 1 (`resources_alt`)**: 2-3 alternates — a genuinely different angle (different author/format), not copies. This powers the "换一批" refresh button in the HTML.
- **Quiz (`quiz`)**: 3-5 self-test questions covering the step's concepts, each with a short answer — powers the "阶段自测" feature.

Favor: official docs, well-known courses/books, repos with stars, articles with substance. Reject: SEO farms, paywalled teasers, dead links. If search is thin, generate fewer resources honestly — never invent URLs.

**Hard rule — direct links only**: every `resources[].url` must open the content itself (a specific video page, a specific article, a book's detail page). NEVER use search-result pages or "search this keyword on site X" as a resource — the learner must click and immediately see the content. Include play-count/view-count in the `title` or `reason` when available, so the learner can judge quality at a glance.

### Phase 4 — Assemble roadmap.json

Build the schema from `references/roadmap-schema.md`:

```json
{
  "topic": "强电二次回路识图",
  "goal": "能独立识读端子排图与回路图",
  "steps": [ { "title": "...", "concepts": "...", "checkpoint": "...", "kind_hint": "video",
               "resources":   [ { "kind": "video", "title": "...", "url": "...", "reason": "..." } ],
               "resources_alt": [ { "kind": "article", "title": "...", "url": "...", "reason": "..." } ],
               "quiz": [ { "q": "...", "a": "..." } ] } ],
  "generated_at": "2026-12-04"
}
```

### Phase 5 — Render & deliver

```
python scripts/render.py roadmap.json -o roadmap.html
```

Then:
- Open the HTML for the user (or tell them the path)
- Offer: "要我把它推到 GitHub Pages / 发给朋友吗？The file is fully self-contained."

## Iteration commands (after the roadmap exists)

The roadmap is a living document while the session is open. Respond to these follow-ups by **editing roadmap.json and re-rendering**:

| User says | Do |
|---|---|
| "第 N 阶段换一批" / "refresh step N" | search again with different queries/angle, replace `resources` of that step (old batch moves to `resources_alt`), re-render |
| "加个素材 <url>" | fetch the page, write kind/title/reason, append to the right step's `resources`, re-render |
| "太浅了/太难了" | adjust step count or depth, re-render |
| "加一个阶段：X" | insert a new step at the right position with resources+quiz, re-render |
| "换个方向，多视频少文章" | re-balance resource kinds, re-render |

Always re-run `render.py` after editing the JSON — the HTML is regenerated, and the user's local notes/progress (localStorage) are unaffected because they key on step index.

## Quality rules

1. Checkpoints must be **self-verifiable** ("能看懂一张简单电气图中的元件符号并说出名称" — not "理解了基础")
2. Resources must be **real and reachable** — search, don't hallucinate URLs
3. Steps must have **dependency order** — a learner should never need step 5 to understand step 2
4. The HTML must work **offline** (no CDN, no JS frameworks) and on **phones** (responsive)
5. The file must be **shareable as-is** — one attachment, anyone can open it

## Examples

See `examples/` for real generated roadmaps (e.g. 强电二次回路识图 for an electrical-engineering beginner).
