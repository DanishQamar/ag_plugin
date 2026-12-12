# Skill Authoring Template & Reference
Author: Danish Qamar <danqam@gmail.com>

## 1. Standard Directory Layout

```text
skills/<skill-name>/
├── SKILL.md            # Required: YAML frontmatter + concise ordered workflow
├── references/         # Optional: Bulky checklists, schemas, templates, specs
├── scripts/            # Optional: Executable helper scripts (chmod +x)
├── examples/           # Optional: Reference input/output examples
└── resources/          # Optional: Static assets or config templates
```

### Discovery Roots
- **Workspace (project-shared):** `<repo>/.agents/skills/<skill-name>/`
- **Global (all projects on machine):** `~/.gemini/config/skills/<skill-name>/`

> Workspace skills take precedence over global skills if both share the same `name`.

---

## 2. Canonical `SKILL.md` Starter Template

```markdown
---
name: my-workflow-name
description: >-
  Use this skill whenever the user asks to <action/goal> for <domain/service>.
  Handles <key capabilities> and enforces <applicable rules or standards>.
---

# My Workflow Name
Author: Danish Qamar <danqam@gmail.com>

Follow this procedure when <short trigger summary>. For detailed checklists or
reference payloads, read [reference.md](./references/reference.md).

## 1. Pre-Flight & Scoping
1. Confirm target files, services, or environments affected.
2. Run any required safety checks (e.g., Memory Safety Gate before builds/tests).

## 2. Execution Steps
1. Step one with exact commands or relative script links: [helper.sh](./scripts/helper.sh).
2. Step two covering domain-specific conventions and edge cases.

## 3. Verification Gate
1. Run syntax/build/unit checks covering all modified artifacts.
2. Confirm outputs match expected contracts and clean up temporary files.
```

---

## 3. Writing Strong `description` Frontmatter

The agent decides whether to load a skill based **solely** on `name` and `description`:

| Quality | Example |
|---|---|
| **Strong** | `Use this skill whenever deploying or auditing a production vBNG server. Runs host preflight checks, validates DPDK/NIC readiness, and exports JSON/CSV reports.` |
| **Weak** | `Helps with servers.` *(too vague — agent won't know when to activate it)* |

Rules for `description`:
- Write in third-person (`"Use this skill whenever..."`, `"Guides the agent through..."`).
- State **what** the skill does AND **when** to trigger it.
- Include concrete domain keywords, tool names, or service names.

---

## 4. Anti-Patterns to Avoid
- **Missing or malformed frontmatter:** Without valid `name` and `description` inside `--- ... ---`, the skill will not be discovered cleanly.
- **Monolithic `SKILL.md`:** Dumping 400+ lines of boilerplate into `SKILL.md` wastes context tokens; move reference tables and templates into `references/`.
- **Rule disguised as a Skill:** Always-on invariants (like author headers or memory gates) belong in `rules/*.md` with `trigger: always_on`, not in an on-demand skill.
- **Broken relative links or unexecutable scripts:** Always test links and `chmod +x` helper scripts before finishing.
