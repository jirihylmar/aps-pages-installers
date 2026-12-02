---
name: impact-preview
description: List, before the work, what else a change to given files or directories has to move, or where a name (an endpoint, a command) is used - the project's own skills and commands that name each file, the current documents and tests that cite it, the entry document's Operate and Rebuild rows, the documents registered for update-progress Step 7, and which distributed check will look at it at commit - and which changed files nothing names. Advisory and read-only. Use before changing files, to see what else must change with them; before a commit, with --staged; and in place of grepping the skills for a path by hand.
---

# Impact preview

Read `.claude/skills/impact-preview/SKILL.md` completely and apply its canonical rules. Run the
shared tool from the project root:

```bash
python3 .claude/skills/impact-preview/impact_preview.py <path or name>...  # files you are about to change
python3 .claude/skills/impact-preview/impact_preview.py --staged           # what the commit records
python3 .claude/skills/impact-preview/impact_preview.py --diff origin/main # the working tree against a commit
```

It is advisory: it writes nothing, changes no check, and exits `0` unless its input cannot be read
(`2`). It finds what cites a path or name literally, and test suites that appear to read a path's
folder through a glob or the folder's name: a heuristic, whose measured precision the canonical
SKILL.md gives. Do not reproduce its lookups in Codex prose; this adapter and Claude run the same
tool.
