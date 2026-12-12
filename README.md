# Antigravity Global Config (`~/.gemini/config`)

Personal Antigravity customizations—**rules**, **skills**, **plugins**, and **MCP server definitions**—version-controlled directly in `~/.gemini/config`.

## Repository Structure

### Tracked
- `rules/` — Global Antigravity rules
- `skills/` — Standalone global skills
- `plugins/` — Installed/custom plugins (`plugin.json`, bundled skills, scripts, etc.)
- `mcp_config.json` — MCP server definitions *(use `${VAR}` placeholders instead of hardcoded secrets)*
- `.gitignore` — Excludes personal settings, local state, secrets, and caches
- `README.md` — Setup and workflow guide

### Ignored (Machine-Local & Sensitive)
- `config.json` — Local user settings and plugin enable/disable state
- `projects/` — Local workspace metadata
- `.migrated`, `global_workflows/` — Local migration markers and legacy backups
- `.env*`, `*.key`, `*.pem`, `*secret*.json`, `*credential*.json`, `*token*.json`
- `__pycache__/`, `node_modules/`, build outputs, and OS/editor temp files

---

## How to Clone into `~/.gemini/config` Without Issues

> **Why not just run `git clone`?**
> If Antigravity has already run on your machine, `~/.gemini/config` **already exists and is non-empty** (`config.json`, `projects/`, `.migrated`, etc.). A plain `git clone <url> ~/.gemini/config` will fail with:
> `fatal: destination path '~/.gemini/config' already exists and is not an empty directory.`

Use the appropriate option below:

### Option A: Existing `~/.gemini/config` Folder (Recommended / Most Common)
This safely attaches the repository in place **without deleting or overwriting** your local `config.json`, `projects/`, or `.migrated` files.

#### Linux / macOS / WSL
```bash
mkdir -p ~/.gemini/config
cd ~/.gemini/config

git init -b main
git remote add origin git@github.com:DanishQamar/ag_plugin.git
git fetch origin
git checkout -B main origin/main
```

#### Windows (PowerShell)
```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.gemini\config" | Out-Null
Set-Location "$HOME\.gemini\config"

git init -b main
git remote add origin git@github.com:DanishQamar/ag_plugin.git
git fetch origin
git checkout -B main origin/main
```

> **HTTPS alternative:** If SSH keys are not configured on the machine, replace `git@github.com:DanishQamar/ag_plugin.git` with `https://github.com/DanishQamar/ag_plugin.git`.

#### If `git checkout` Reports a File Collision
Because `git checkout -B main origin/main` does **not** use `-f`, Git will safely stop if an existing local file (such as `mcp_config.json` or a local rule/skill) has the same path as a file in the repo:

1. Back up the colliding file(s), e.g.:
   ```bash
   mv ~/.gemini/config/mcp_config.json ~/.gemini/config/mcp_config.json.bak
   ```
2. Re-run:
   ```bash
   git checkout -B main origin/main
   ```
3. Merge any local settings you still need from the `.bak` file, then delete the `.bak` file.

---

### Option B: Fresh Machine (`~/.gemini/config` Does Not Exist Yet)

#### Linux / macOS / WSL
```bash
git clone git@github.com:DanishQamar/ag_plugin.git ~/.gemini/config
```

#### Windows (PowerShell)
```powershell
git clone git@github.com:DanishQamar/ag_plugin.git "$HOME\.gemini\config"
```

---

## Day-to-Day Sync

Pull the latest rules, skills, and plugins onto any machine:
```bash
cd ~/.gemini/config
git pull --rebase
```

---

## Pre-Commit Checklist

Before committing and pushing changes to `rules/`, `skills/`, `plugins/`, or `mcp_config.json`:

1. **Verify ignored files stay untracked:**
   ```bash
   cd ~/.gemini/config
   git status
   ```
   Confirm `config.json`, `projects/`, `.migrated`, `global_workflows/`, and `__pycache__/` do not appear.
2. **Scan staged changes for secrets or hardcoded home paths:**
   ```bash
   git diff --cached | grep -iE "(api[_-]?key|secret|token|password|bearer|/home/|/Users/|C:\\\\Users)"
   ```
3. **Check `mcp_config.json`:** Ensure no literal tokens or API keys were added (use `${VAR}` environment variables instead).
4. **Avoid nested `.git` directories:** Confirm no sub-folder has its own `.git` directory before adding:
   ```bash
   find ~/.gemini/config -mindepth 2 -name .git
   ```
5. **Keep plugin paths relative:** Scripts and references inside `SKILL.md` or `plugin.json` should use relative paths, not machine-specific paths.

---

## Exporting an Individual Plugin

An Antigravity plugin is a plain folder containing `plugin.json` and its bundled subdirectories (`skills/`, `rules/`, `agents/`, `mcp_config.json`, `hooks.json`, `assets/`).

- **`.tar.gz` archive (Linux / macOS / WSL):**
  ```bash
  tar -czf <plugin-name>.tar.gz -C ~/.gemini/config/plugins <plugin-name>
  # Extract on another machine:
  mkdir -p ~/.gemini/config/plugins && tar -xzf <plugin-name>.tar.gz -C ~/.gemini/config/plugins
  ```
- **`.zip` archive (Windows / Linux):**
  ```bash
  (cd ~/.gemini/config/plugins && zip -r ~/<plugin-name>.zip <plugin-name>)
  ```
- **Direct copy via `rsync`:**
  ```bash
  rsync -avz ~/.gemini/config/plugins/<plugin-name>/ user@remote-server:~/.gemini/config/plugins/<plugin-name>/
  ```
