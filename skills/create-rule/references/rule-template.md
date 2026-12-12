# Rule Authoring Template & Reference
Author: Danish Qamar <danqam@gmail.com>

## 1. Discovery Locations & Precedence

| Scope | Path | Frontmatter Supported? | Notes |
| :--- | :--- | :--- | :--- |
| **Workspace Rule** | `<repo>/.agents/rules/<rule-name>.md` | Yes (`trigger`, `description`, `globs`) | Version-controlled; shared with team; takes precedence over global rules |
| **Directory Rule** | `<dir>/GEMINI.md` or `<dir>/AGENTS.md` | No (always active for subtree) | Inherited walking up from CWD to repository root |
| **Global Rule** | `~/.gemini/config/rules/<rule-name>.md` | Yes (`trigger`, `description`, `globs`) | Applies across all workspaces on the machine |

> Rules are automatically deduplicated by resolved file path; a rule is never injected twice in a single turn.

---

## 2. Trigger Mode Guide (`rules/*.md`)

| `trigger` | When Loaded | Best For |
| :--- | :--- | :--- |
| `always_on` | Every conversation turn | Universal invariants (plan-first gate, memory safety gate, author headers) |
| `model_decision` | On demand when `description` matches task | Domain/stack rules (e.g., C memory safety, Angular UI, Go API contracts) |
| `glob` | When matching files are in scope (`globs:`) | File-type specific rules (`*.c`, `*.go`, `docker-compose*.yml`) |
| `manual` | Only when explicitly referenced | Rare or strict opt-in audit constraints |

---

## 3. Canonical Rule Starter Template (`rules/<rule-name>.md`)

```markdown
---
trigger: always_on
description: "Concise one-sentence summary of what this rule enforces and when it applies."
---
# Rule: <rule-name>
Author: Danish Qamar <danqam@gmail.com>

## Description
Clear summary of the invariant, standard, or constraint this rule enforces.

## Context
- **Scope:** Workspace-specific rule (`.agents/rules/<rule-name>.md`) / Global rule (`~/.gemini/config/rules/<rule-name>.md`)
- **Created via skill:** `create-rule`

## Guidelines & Constraints

1. **<Constraint Group 1>:**
   - Concrete, verifiable requirement ("must" / "never").
   - Exact command, format, or schema if applicable.

2. **<Constraint Group 2>:**
   - Edge-case handling and failure behavior.
```

---

## 4. Size Limits & Context Budget
- **Per-File Cap (`24 KB` / `24,000` bytes):** Any rule exceeding `24,000` bytes (after expanding `@[label](path)` includes) is truncated on line boundaries.
- **Aggregate Rules Budget (`20,000` tokens):** Always-on and global rules share a dedicated `20,000`-token budget. Over-budget rules are demoted from inline text to file path pointers. Prefer `model_decision` or `glob` triggers for large domain rules.

---

## 5. Anti-Patterns to Avoid
- **Procedural Runbook Disguised as a Rule:** Multi-step workflows belong in a **Skill** (`.agents/skills/`), not an `always_on` rule.
- **Bloated `always_on` Rules:** Large prose or duplicated examples consume the `20,000`-token rules budget on every turn.
- **Frontmatter in `GEMINI.md` / `AGENTS.md`:** Directory-based `GEMINI.md` and `AGENTS.md` files do not use YAML frontmatter.
- **Vague Guidelines:** Avoid untestable statements like "write clean code"; specify exact patterns, thresholds, or forbidden constructs.
