---
name: create-rule
description: Automatically scaffolds and registers a new workspace instruction rule under .agents/rules/
---

# Create Rule

1. Ask the user to provide the **Rule Name** (e.g., "strict-go-interfaces") and a detailed **Description** of the constraint or behavior to enforce.

2. Normalize the provided Rule Name:
   - Convert all characters to lowercase.
   - Replace spaces with hyphens to make it a valid file slug.

3. Verify if the target directory `.agents/rules/` exists. If it does not, create it immediately.

4. Create a new file at `.agents/rules/[rule-slug].md`.

5. Write the following scaffold template into the file, dynamically replacing the placeholders:
```markdown
   # Rule: [Rule Name]
   
   ## Description
   [User Provided Description]
   
   ## Context
   - **Scope:** Workspace-specific rule
   - **Created via workflow:** `create-new-agent-rule`
   
   ## Guidelines & Constraints
   <!-- Add specific technical requirements, patterns to enforce, or forbidden practices here -->
```

