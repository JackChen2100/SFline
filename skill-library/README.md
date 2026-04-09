# Skill Library

This directory is the local source-of-truth for custom Codex skills in this workspace.

Use it as follows:
- Put each skill in its own folder named with lowercase letters, digits, and hyphens only.
- Keep the required files inside each skill folder: `SKILL.md` and, when needed, `agents/openai.yaml`.
- Add `scripts/`, `references/`, or `assets/` only when the skill truly needs them.
- Keep `SKILL.md` compact and move detailed material into `references/` when necessary.
- Treat this library as the editable repository; copy or install skills elsewhere only when needed.

Current library skills:
- `pptx`
