---
name: create-rule
description: >-
  Use this skill whenever the user asks to create, add, scaffold, refactor, or
  standardize an Antigravity agent rule (global, workspace, or directory-scoped).
  Enforces Rule vs. Skill fit, trigger selection, YAML frontmatter, 24 KB /
  context-budget limits, author attribution, and validation.
---

# Create Rule
Author: Danish Qamar <danqam@gmail.com>

Follow this procedure whenever authoring or updating an Antigravity rule so every constraint is clear, scoped properly, and respectful of context budgets. For starter templates, discovery roots, trigger modes, and anti-patterns, read [rule-template.md](./references/rule-template.md).

## 1. Confirm Rule Fit, Scope & Naming
1. **Rule vs. Skill Check:**
   - Create a **Rule** for permanent constraints, invariants, safety gates, or coding standards that must be enforced automatically.
   - Recommend a **Skill** instead (`~/.gemini/config/skills/` or `.agents/skills/`) for repeatable multi-step procedures, runbooks, or tool workflows that should load on demand.
2. **Determine Scope & Location:**
   - **Global rule:** `~/.gemini/config/rules/<rule-name>.md` — applies across all repositories on the machine.
   - **Workspace rule:** `<repo>/.agents/rules/<rule-name>.md` — version-controlled and shared with the repository team.
   - **Both:** Create identical copies in both locations when the user wants repo sharing plus machine-wide enforcement.
   - **Directory-scoped rule:** `<dir>/GEMINI.md` or `<dir>/AGENTS.md` — applies only to that directory and its subdirectories (always active, no YAML frontmatter).
3. **Normalize Name:**
   - Use lowercase, hyphenated `kebab-case` (e.g., `memory-safe-gate.md`, `c-memory-safety.md`).
   - Check existing rules in the target location to avoid conflicting or duplicating an existing rule.

## 2. Plan Before Writing (`always-plan-first`)
1. Draft an implementation plan artifact (`implementation_plan_<YYYYMMDD_HHmm>.md`) with `RequestFeedback: true` specifying:
   - Rule objective, scope/location, and trigger mode
   - Exact file path(s) to create or update
   - Verification steps
2. Wait for explicit user approval before writing or modifying rule files.

## 3. Select Trigger Mode & Enforce Context Budget
1. **Choose the Narrowest Effective Trigger** (for `rules/*.md`):
   - `always_on`: Critical invariants that must apply on every turn (safety gates, planning discipline, author headers).
   - `model_decision`: Domain-specific constraints that apply only when relevant (requires a clear `description:` so the model knows when to activate it).
   - `glob`: Constraints tied to specific file patterns (e.g., `*.go`, `ui/**/*.ts`).
   - `manual`: Opt-in constraints invoked explicitly by the user.
2. **Respect Antigravity Size & Budget Caps:**
   - Keep every rule strictly under **`24,000` bytes (`24 KB`)** — larger files are truncated on line boundaries.
   - Keep `always_on` rules concise because all always-on and global rules share a **`20,000`-token aggregate budget** (over-budget rules are demoted to file path pointers).

## 4. Author the Rule File
1. **Frontmatter:**
   - For `rules/*.md`, include valid `---` YAML frontmatter with `trigger:` and a concise `description:` (plus `globs:` when `trigger: glob`).
   - For standalone `GEMINI.md` / `AGENTS.md`, omit YAML frontmatter.
2. **Standard Structure & Author Attribution:**
   - Include `# Rule: <rule-name>` and `Author: Danish Qamar <danqam@gmail.com>` at the top.
   - Organize into `## Description`, `## Context` (scope + created via), and numbered `## Guidelines & Constraints` with concrete, testable requirements (avoid vague advice).

## 5. Verification Gate
Before marking the rule complete, verify:
1. **Frontmatter & Size:** Confirm valid YAML frontmatter (for `rules/*.md`), `trigger` is valid, and file size is `< 24,000` bytes (`wc -c`).
2. **Author Attribution:** Confirm `Author: Danish Qamar <danqam@gmail.com>` is present near the top of the file.
3. **No Duplication:** Confirm the rule does not contradict or duplicate existing rules in `.agents/rules/` or `~/.gemini/config/rules/`.
4. **Global/Workspace Parity (if both):** Run `diff -u ~/.gemini/config/rules/<rule-name>.md <repo>/.agents/rules/<rule-name>.md` to confirm exact parity.
