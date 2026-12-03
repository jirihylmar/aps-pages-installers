---
name: decision-guard
description: List this project's governing decisions and refuse live text that contradicts them - the operator's decisions declared in .claude/governing-decisions.json, each with one home per language, the wording it replaced, planted sentences that prove the refusal, what in the code enforces it and the dated mistake that broke it. Use at session start to list the decisions and what broke each one; before committing text that touches a decided subject; when the commit guard refuses with a decision-guard finding; and when the operator gives or restates a decision, to record it in the declaration in the same commit. A project with no .claude/governing-decisions.json is not affected.
---

# Governing decisions

Read `.claude/skills/decision-guard/SKILL.md` completely and apply its canonical rules. Run the
shared checker from the project root:

```bash
python3 .claude/skills/decision-guard/decision_guard.py --list            # the decisions, what broke each one
python3 .claude/skills/decision-guard/decision_guard.py --check           # the tracked files, as they are now
python3 .claude/skills/decision-guard/decision_guard.py --check --staged  # what the commit records
```

Exit `0` nothing contradicts (`--check` prints nothing when the project declares nothing; `--list`
says it declares none), `1` findings, `2` NOT CHECKED, never read as clean. Each refusal names the
file (and the line where there is one), the decision and the home to read; a contradiction or a copy
also says how the operator's new words supersede the decision in the same commit. Do not reproduce
or weaken the checks in Codex prose; this adapter and Claude run the same executable checker.
