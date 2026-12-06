---
name: impact-preview
description: List, before the work, what else a change to given files or directories has to move, or where a name (an endpoint, a command) is used - the project's own skills and commands that name each file, the current documents and tests that cite it, the entry document's Operate and Rebuild rows, the documents registered for update-progress Step 7, and which distributed check will look at it at commit - and which changed files nothing names; and, before the design, which existing parts a request should build on (router.py, the project's own .claude/router or word overlap). Advisory and read-only. Use before designing a request, with router.py; before changing files, to see what else must change with them; before a commit, with --staged; and in place of grepping the skills for a path by hand.
---

# Impact preview

Read `.claude/skills/impact-preview/SKILL.md` completely and apply its canonical rules. Run the
shared tool from the project root:

```bash
python3 .claude/skills/impact-preview/impact_preview.py <path or name>...  # files you are about to change
python3 .claude/skills/impact-preview/impact_preview.py --staged           # what the commit records
python3 .claude/skills/impact-preview/impact_preview.py --diff origin/main # the working tree against a commit
python3 -I .claude/skills/impact-preview/router.py --goal "the request"  # before the design: the parts to build on
```

Both are advisory: they change no check and exit `0` unless their input cannot be read (`2`); they
write nothing but the router's own record, kept only with `--record` (or `SYNDICATE_ROUTER_RECORD=1`)
for the commit guard's `router at commit` line. `router.py` runs the project's own `.claude/router` when there is one, else word
overlap over the tracked files of the project and of the members its `progress.json` `relations`
block declares and this host holds (`router.py --members` says where they are; nothing of a member
is run), and answers in two lists: `tools that already do it:` (the commands and skills) before
`files to build on:`; when no part holds two of the request's words, the best three as `near misses,
below the bar`, and a line when the request reads as process rather than as a capability. State a
request, a brief or a lane's goal as the capability, in one sentence. Run the preview twice: advisory
at the plan, on the planned paths, and complete at the end, on what changed. A list of asks is routed
per ask; when nothing clears the bar the words no file holds are named. What a task adds is kept
reachable: `router.py --reachable <paths> --write-map --goal "<capability>"` (update-progress Step 7b)
adds an entry to `.claude/router-map.json` for what the router does not find, and
`router.py --ledger` says whether the work built on what it named. `impact_preview.py` finds what cites a path or name literally, and
test suites that appear to read a path's folder through a glob or the folder's name: a heuristic,
whose measured precision the canonical SKILL.md gives. Do not reproduce their lookups in Codex
prose; this adapter and Claude run the same tools.
