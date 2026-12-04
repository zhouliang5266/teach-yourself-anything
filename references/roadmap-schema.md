# roadmap.json Schema

All fields are tolerant: missing optional fields simply render blank. `render.py` never crashes on missing keys.

```jsonc
{
  "topic": "Git & GitHub from zero",          // required — displayed as the page title
  "goal": "push my own projects confidently",  // optional — shown under the header
  "lang": "zh",                                // optional — "zh" | "en" (auto-detected from topic if omitted)
  "generated_at": "2026-12-04",                // optional — free-form date string
  "steps": [                                   // required — ordered, dependency-first
    {
      "title": "Version control basics",       // required
      "concepts": [                            // string[] OR multiline "\n" string
        "working directory vs staging vs history",
        "commit as a snapshot, not a diff"
      ],
      "checkpoint": "You can explain what `git status` shows and why",  // required — must be self-verifiable
      "kind_hint": "video",                    // optional — video | article | book | doc | repo (badge only)
      "resources": [                           // batch 0 — primary picks (rendered by default)
        { "kind": "video", "title": "...", "url": "...", "reason": "..." }
      ],
      "resources_alt": [                       // optional — batch 1 alternates; HTML "换一批/refresh" toggles between batches
        { "kind": "article", "title": "...", "url": "...", "reason": "..." }
      ],
      "quiz": [                                // optional but recommended — 3-5 self-test items
        { "q": "What does `git status` show?", "a": "Files changed in working dir vs staging vs HEAD" }
      ]
    }
  ]
}
```

## Interactive features baked into the HTML (localStorage, no backend)

| Feature | Mechanism |
|---|---|
| 换一批 refresh | toggles `resources` ↔ `resources_alt` per step |
| 阶段自测 self-test | renders `quiz[]` with reveal-answer buttons |
| 写笔记 notes | per-step textarea persisted to `localStorage` (key: `tya-note-<idx>`) |
| 添加素材 add resource | local form appends to the step view (localStorage `tya-extra-<idx>`) |
| 进度 progress | "标记完成" per step + header progress bar (`tya-done-<idx>`) |
| 👍👎 feedback | stored locally, displayed as a badge on the resource |


## Rules the generator (skill) must follow

1. `checkpoint` must be **self-verifiable** by the learner without an external judge.
2. Steps are ordered **dependency-first** — never require step N+1 to understand step N.
3. `resources[].url` must come from real search — never fabricated.
4. No personal data in the file: topic/steps/resources are shareable content by design.
