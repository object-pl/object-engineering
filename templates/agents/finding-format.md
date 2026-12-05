# Finding format

Every review agent returns its findings as a JSON array in this format. The verifier answers each finding by its `id`.

```json
[
  {
    "id": "bugs-1",
    "reviewer": "bugs | security | end-state | architecture",
    "file": "src/projects/list.ts",
    "line": 42,
    "summary": "The owner filter is skipped when the page size is zero.",
    "scenario": "User A calls GET /v1/projects?pageSize=0. The early return on line 42 runs before the owner filter and returns every project, including those of user B. Expected: an empty list or a 400.",
    "tag": "Important | Nit | Pre-existing"
  }
]
```

- `file` and `line` point at the place where the failure starts, in the pull request's head.
- `scenario` names a concrete input or state, what the code does with it and what it should do.
- `tag`: Important is a bug this pull request introduces, Nit a minor issue, Pre-existing a bug that was there before.

A finding without a file, a line or a scenario is dropped before verification.
