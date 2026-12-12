---
name: create-skill
description: >-
  Use this skill whenever the user asks to create, scaffold, design, or
  standardize a new Antigravity skill (global or workspace-scoped). Enforces
  official Antigravity skill structure, YAML frontmatter rules, progressive
  disclosure via references/ and scripts/, author attribution, and validation.
---

# Create Skill
Author: Danish Qamar <danqam@gmail.com>

Follow this procedure whenever creating a new Antigravity skill so every skill is discoverable, token-efficient, and maintainable. For the starter template, directory layout, frontmatter examples, and anti-patterns, read [skill-template.md](./references/skill-template.md).

## 1. Confirm Skill Fit, Scope & Naming
1. **Skill vs. Rule Check:**
   - Create a **Skill** for repeatable multi-step procedures, runbooks, checklists, or tool workflows (loaded on demand via progressive disclosure).
   - Recommend a **Rule** instead (`~/.gemini/config/rules/*.md` or `.agents/rules/*.md`) if the requirement is a permanent constraint or invariant that must apply on every turn.
2. **Determine Scope:**
   - **Global skill:** `~/.gemini/config/skills/<skill-name>/` — applies across all repositories on the machine.
   - **Workspace skill:** `<repo>/.agents/skills/<skill-name>/` — version-controlled and shared with the repository team.
   - **Both:** Create identical copies in both locations when the user wants repo sharing plus machine-wide availability.
3. **Normalize Name:**
   - Use lowercase, hyphenated `kebab-case` (e.g., `deploy-prod`, `update-ui-and-api`, `audit-security`).
   - The folder name `<skill-name>` **must** match the `name:` field in `SKILL.md` frontmatter.
   - Check that no conflicting skill with the same name already exists in the target location unless intentionally updating it.

## 2. Plan Before Writing (`always-plan-first`)
1. Draft an implementation plan artifact (`implementation_plan_<YYYYMMDD_HHmm>.md`) with `RequestFeedback: true` listing:
   - Skill purpose, trigger criteria, and chosen scope (global / workspace / both)
   - Exact files to create (`SKILL.md`, optional `references/`, `scripts/`, `examples/`, `resources/`)
   - Verification steps
2. Wait for explicit user approval before creating or modifying skill files.

## 3. Design Structure with Progressive Disclosure
Keep `SKILL.md` concise and actionable (target `< 120` lines):
- `SKILL.md` *(required)*: YAML frontmatter + numbered workflow steps + verification gate.
- `references/` *(optional)*: Put bulky checklists, templates, JSON schemas, API specs, or command catalogs here and link them with relative Markdown links (`./references/<file>.md`) so they are only loaded when needed.
- `scripts/` *(optional)*: Encapsulate complex or repeatable shell/Python helper commands as executable scripts (`chmod +x`) and link them via `./scripts/<file>`.
- `examples/` & `resources/` *(optional)*: Add only when concrete example inputs/outputs or static assets genuinely help execution.

## 4. Author `SKILL.md` & Supporting Files
1. **YAML Frontmatter (Required):**
   - `name`: Exact lowercase hyphenated skill directory name.
   - `description`: Written in **third-person**, clearly stating **what** the skill does and **when** the agent should activate it (include concrete trigger keywords/contexts).
2. **Author Attribution:**
   - Include `Author: Danish Qamar <danqam@gmail.com>` directly below the `# <Title>` heading in `SKILL.md` and in the header comment of any created scripts (never in strict `.json` files).
3. **Content Discipline:**
   - Focus strictly on unique project/domain procedures, ordering, and invariants — do not pad with generic coding advice the agent already knows.
   - Always end `SKILL.md` with a concrete **Verification Gate** describing how to prove the workflow succeeded.

## 5. Verification Gate
Before marking the new skill complete, verify:
1. **Discovery & Frontmatter:** Confirm `<target>/<skill-name>/SKILL.md` exists, begins with valid `---` YAML frontmatter, `name` matches the directory name, and `description` clearly states both *what* and *when*.
2. **Relative Links:** Confirm every `./references/...`, `./scripts/...`, `./examples/...`, and `./resources/...` link in `SKILL.md` points to an existing file.
3. **Scripts (if any):** Confirm all scripts are executable (`chmod +x`), include `Author: Danish Qamar <danqam@gmail.com>`, and pass syntax checks (`bash -n` for shell, `python3 -m py_compile` for Python).
4. **Global/Workspace Parity (if both):** Run `diff -ru` between the global and workspace skill directories to confirm exact parity.
