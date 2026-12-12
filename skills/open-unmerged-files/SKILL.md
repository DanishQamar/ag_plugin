---
name: open-unmerged-files
description: >-
  Use this skill when the user asks to open unmerged files, git merge conflict
  files, or conflicted paths in the IDE / editor.
---

# Open Unmerged Files in IDE

Opens all files currently in Git's `Unmerged paths` in the user's IDE and summarizes the conflict count for each file.

## Steps

1. **List unmerged files in the current repository:**
   ```bash
   git diff --name-only --diff-filter=U
   ```
   If the output is empty, inform the user that there are no unmerged files in the current repository and stop.

2. **Open all unmerged files in the IDE:**
   Detect the available IDE CLI (`agy-ide`, `antigravity-ide`, `code`, or `agy`) and open the files:
   ```bash
   IDE_BIN=$(command -v agy-ide || command -v antigravity-ide || command -v code || command -v agy)
   if [ -n "$IDE_BIN" ]; then
       git diff --name-only --diff-filter=U | xargs -r "$IDE_BIN"
   else
       echo "No IDE CLI (agy-ide, antigravity-ide, code, agy) found in PATH."
   fi
   ```

3. **Count conflict markers per unmerged file:**
   ```bash
   git diff --name-only --diff-filter=U | xargs -r grep -c "^<<<<<<< " || true
   ```

4. **Report to the user:**
   Present a concise markdown table listing each opened file with a clickable `file://` link and its conflict count.
