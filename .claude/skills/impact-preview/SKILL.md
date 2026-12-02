---
name: impact-preview
description: List, before the work, what else a change to given files or directories has to move, or where a name (an endpoint, a command) is used - the project's own skills and commands that name each file, the current documents and tests that cite it, the entry document's Operate and Rebuild rows, the documents registered for /update-progress Step 7, and which distributed check will look at it at commit - and which changed files nothing names. Advisory and read-only. Invoke before changing files, to see what else must change with them; before a commit, with --staged; and in place of grepping the skills for a path by hand.
---

# impact-preview

A change to a file is rarely only that file. A document cites it, a skill teaches the old way of
using it, a test pins it, the entry document's `## Operate and Rebuild` section names it, a check
at commit looks at it. This skill lists that footprint **before** the work, from what every project
already has, so the other places move in the same change instead of being found afterwards.

## Why it exists

cad-designer's hand-off of 2026-12-01 on low-token operation named it as one of three problems
every project has: the impact of a change found only after the fact, at review or in the next
session, which costs a second round. Its own answer was an impact preview. The engine adopted it in
phase 242 (syndicate-playbooks-examples' `docs/low-token-operation-intake-2026-12.md`, row LT-5), in a first version that needs
no project map: it reads only what is tracked. It changes no check, and nothing depends on its
answer.

## Run it

```bash
python3 .claude/skills/impact-preview/impact_preview.py <path or name>...  # files you are about to change
python3 .claude/skills/impact-preview/impact_preview.py --staged           # what the commit records, from the index
python3 .claude/skills/impact-preview/impact_preview.py --diff origin/main # what the working tree changes against a commit
python3 .claude/skills/impact-preview/impact_preview.py --json -C <dir> <path>   # one JSON object, another checkout
```

`--cap N` (default 20) bounds the list of paths nothing names and each check's list of paths;
`--folder-cap N` (default 8) bounds each path's suites that read its folder. Each says how many it
withheld.

What an argument stands for:

- **A file** is itself. Its path is searched, and also its text exactly as typed when that differs
  and does not hold the path (`scripts//x.sh`; `./scripts/x.sh` holds it and adds nothing). A path
  is resolved against the directory the tool runs in (`-C`, symbolic links resolved).
- **A directory** is itself and the tracked files under it. The directory is searched as a path,
  which also finds it written with a trailing `/`, and each tracked file under it gets a block of
  its own. A file under the directory never names the directory: it is part of the change.
- **A name**: an argument that holds `://` or does not resolve inside the work tree, such as an
  endpoint `/api/x`, a command `/refresh-accounts`, a URL or a path in another checkout. It is
  searched as text exactly as given, with no check, test name or location. A word that does
  resolve inside the work tree (`UserAuth`) is a path that is not tracked yet, which is searched the
  same way.

## What each section means

For each changed path that something names or a suite reads by its folder, a block:

| Section | What it lists | What to do |
|---|---|---|
| `skills and commands` | This project's own `.claude/skills/*/SKILL.md`, `.agents/skills/*/SKILL.md` and `.claude/commands/*.md` that name the path, and the skill whose directory holds it (`holds it`). The distributed defaults `.claude/distribution-manifest.json` lists are left out. | Read each before the change. Whether the change then needs the skill updated is `/update-progress` Step 7's question. |
| `documents` | `README.md`, `CLAUDE.md` and `AGENTS.md` at any depth, and the text files under `docs/`, that name the path, with the lines. | Bring each into line in the same change, where the change makes it untrue. |
| `not kept current, not listed` | How many documents under an `_archive/` or `archive/` directory, under `docs/handoff/`, or with a date in their path (a dated record, as `docs-check` reads a date) also name it. | Nothing: a record says what was true on its date and is not revised. |
| `tests` | Test files that name the path, and tests whose own name follows the path's name (`by its name`): `test_<name>`, `test-<name>`, `<name>.test.*`, `<name>_test.*`, `<name>.spec.*`. A test file is one under a `test`, `tests`, `__tests__`, `spec` or `specs` directory, or named as a test. | Run them after the change; change the ones that pin the old behaviour. |
| `suites that read its folder` | Test files that do not cite the path but appear to read it with the rest of a folder: they name a directory holding it as a whole path of two segments or more, or the tail of one (`.claude/skills/`, `_project-template/.claude/skills`; never `.claude/skills/other/SKILL.md`, a path built under it such as `skills/$f/`, or a tail with another path written before it, `$ROOT/other/.claude/skills`), or hold a glob (`*`, `**`, `?`) that matches it or a directory holding it from any directory down, a root written as a variable left off (`$T/.claude/skills/*/SKILL.md`). Each is shown at its strongest line, with its `evidence` (below). Strongest evidence first, then nearest, then by path, up to `--folder-cap`, with how many were withheld. A heuristic: see what it does not see. | Run them after the change, the `root` and `plain` ones first. |
| `operate and rebuild` | Rows of the `## Operate and Rebuild` section of `CLAUDE.md` or `AGENTS.md` that name the path, with the row's label. | Keep the row true (`/update-progress` Step 7a); `operations-check` reads it. |
| `registered for /update-progress Step 7` | Entries of the project's Step 7 registry that name the path, or register a document under a directory given. | Update the registered document when its condition fits. |

How a suite's line is weighed, in `suites that read its folder`:

- **Not counted** when the line excludes the folder (`exclude`, `exempt`, `ignore`, `--exclude`,
  `:!`, `:(exclude)`, `-not -path`, `-prune`, `grep -v`, `.gitignore`, `startswith(...)` then
  `continue`, a `case` arm `) continue`), only creates it (`mkdir`, `touch`, `tee`, `makedirs`,
  `.mkdir(`, `.write_text(`, a redirection to it, the last operand of `cp`, `mv`, `install`, `rsync`
  or `ln`, a copy call's destination), or is under the home (`~`, `$HOME`, `${HOME}`, a variable
  holding `home`). A test file that holds data (`test-results.txt`, a fixture's `.json`) is no suite.
- **A folder held in a shell variable** (`TPL="$ROOT/_project-template/.claude"`) counts as a whole
  only where the variable is used as one (`"$TPL"`, `"$TPL/<name>"`, `"$TPL"/*`). Where every use names a
  path below it (`"$TPL/commands/setup.md"`, or `"$TPL/$f.md"` with `for f in setup start-session` or
  `f=setup` before it), only those paths count. Handing it to another variable
  (`export ESTATE_PROBE_DIR="$PDIR"`) is not a use.
- **`evidence`**, strongest first: `root` (joined to a root named for the repository: `$ROOT`,
  `$REPO_ROOT`, `$TPL`, `$TEMPLATE_DIR`, `$HERE`, Python's `root`), `plain` (no root, or another),
  `weak` (a temporary root, a name of one or two characters or holding `tmp`, `temp`, `fixture`,
  `sandbox`, `scratch`, `fake`, `mock`, `stub`, `work`, `dest` or `dst`; a message, `echo`, `printf`,
  `print`, `ok`, `bad`, `fail` and the like; a data line `"live": [...]`; `"x" in out`; two plain words
  before it in quotes), `comment`. Each suite is shown at its strongest, nearest line.

A file names a path when it holds the path itself, or the path's **name** when that name is
distinctive. The name is the file name without its extension (`deploy-prod` for
`scripts/deploy-prod.sh`); a skill's `SKILL.md` is called by its directory's name. A name is
distinctive when it has five characters or more and holds a letter and a `-`, `_`, digit or a
lower-to-upper case change (`deploy-prod`, `decision_guard`, `UserAuth`); `main`, `router`, `SKILL`
or `README` alone would find every mention of the word, so only the path is searched for them. The
block's first line says which name was searched besides the path. The match is literal and
case-sensitive, as `grep -F` is, and a file never names itself. A directory is called by its
whole name (`deploy-xy` for `.claude/skills/deploy-xy`).

`skills and commands` lists everything `/start-session`'s skill-owner grep
(`grep -l -F -- '<path or name>' .claude/skills/*/SKILL.md .agents/skills/*/SKILL.md .claude/commands/*.md`,
the manifest's defaults left out) lists for the argument as typed (a path, a directory or a name),
and for its name when the name is distinctive, except the changed files themselves (for a directory,
the files under it) and any file git does not track. A name that is not distinctive is not
searched: grep for it by hand when it is the word the skills use.

After the blocks:

- **Checks that will look at these paths**, grouped by check. The table is the commit guard's
  (`.claude/hooks/pre-commit`), and the engine's suite holds it to the guard:

  | Path | Check | When |
  |---|---|---|
  | `progress.json` | `progress-check` | at commit: refuses data loss, notes warnings |
  | anything under `docs/`, added or changed | `docs-check` | at commit: notes |
  | an image under `docs/architecture/` (`.png`, `.jpg`, `.jpeg`) | `docs-check` | at commit: refuses one too large to read |
  | a live path of an enforced decision in `.claude/governing-decisions.json` (its `live` globs minus `exempt`) | `decision-guard` | at commit: refuses the wording the decision replaced, and a copy of a sentence of its home |
  | a home, a pointer of an enforced decision | `decision-guard` | at commit: refuses removing a home or its heading, a copy of its sentences, a pointer that names no home heading |
  | the `enforced_by` file of an enforced decision (not `none: <reason>`) | `decision-guard` | at commit: refuses a commit that removes it |
  | the declaration itself | `decision-guard` | at commit: checks the whole index, refuses a commit that removes it |
  | `.claude/skills/<name>/SKILL.md`, `.agents/skills/<name>/SKILL.md`, `.claude/commands/<name>.md` | the skill-naming guard | at commit: refuses a new name without the project code suffix, notes frontmatter |
  | `CLAUDE.md`, `AGENTS.md` | `operations-check` | **not at commit**: `/update-progress` Step 7a and `/repo-hygiene` run it |

  The decision rows hold once the declaration is tracked. The declaration is judged by
  decision-guard itself: its `read_text()`, `validate()` and `glob_re()`, from the copy the commit
  guard runs (`.claude/skills/decision-guard/decision_guard.py`, compiled in memory, so no bytecode
  is written). A declaration it rejects (not JSON, not version 1, a field missing or wrong), one that
  is not UTF-8 text, and a checker that is missing or does not load are said here once, as
  `decision-guard NOT CHECKED`, because the commit guard then refuses every commit; no decision row
  is listed then.
- **Delivered by the distribution**: changed paths `.claude/distribution-manifest.json` lists. The
  next distribution overwrites a change to them; change them in the engine, or a command through a
  local overlay.
- **Registered for /update-progress Step 7**: every entry of the registry, once, because Step 7
  reads each when its condition, written in words, fits the change. The registry is the splice
  blocks of `.claude/local-overlays/update-progress.md` that `scripts/apply-overlay.py` puts inside
  Step 7 of the delivered `.claude/commands/update-progress.md`: at the first line equal to the
  anchor in the whole file, a `splice-before` on a line after the Step 7 heading or on the line that
  ends Step 7, a `splice-after` on the heading or any line of Step 7. A `splice-before` on the Step 7
  heading lands in Step 6 and is not the registry. An entry is a list item outside a fence whose
  first code span is a tracked path; its documents are its code spans that are tracked paths, never
  a glob. An instruction such as "In `SESSION_CLOSE`, ..." is not an entry.
- **Nothing names N of M changed paths**, then up to `--cap` of them and how many were withheld. How
  many of them a folder's suites read is said there, and each listed one says so: no suite cites it,
  but its folder's suites are listed in its block above. A path nothing names is not proof that
  nothing depends on it: see below.

## Exit codes

| Exit | Meaning |
|---|---|
| `0` | Everything it needed was read. Always, whatever it lists: it is advisory. |
| `2` | It could not read: not a git work tree, a `--diff` base that is not a commit, no paths and neither `--staged` nor `--diff` (or more than one of them), a file it needed that could not be read (a permission, a missing object, an unmerged entry under `--staged`), or a defect in the tool (one line, never Python's exit 1). What it could read is still printed. An argument outside the work tree is a name, never an exit 2. |

`--json` gives `changed` (per argument: `path`, `status` (`A`, `M` or `D` for a file, `directory`
or `name`), `names` (the texts searched), `named`, `distributed`, `skills`, `documents`,
`not_current`, `tests`, `folder_suites` (`count`, `listed`: `path`, `line`, `via`, `levels` above
the file, `evidence`; `withheld`, `cap`), `operate`, `registered`, `checks`; each found file with
its first five `lines`, `more_lines` and `by`: `path`, `name`, `test name` or `location`), `checks`
(grouped), `notes`, `distributed`, `registry`, `unnamed` (`count`, `of`, `listed`, `withheld`,
`cap`, `read_by_folder`: how many of them a folder's suites read, `read_listed`: those of `listed`),
`not_read`, `source` and `exit`. Output is sorted, so two runs over the same tree print the
same bytes.

## What it reads, and what it does not see

- **Tracked files only**, never an untracked one: an untracked skill or document is not seen until
  it is added. With paths or `--diff`, their content in the working tree (a tracked file deleted
  there names nothing); with `--staged`, the index. Symbolic links and submodules are not read.
- **`--diff <base>`** is `git diff <base>`: an untracked file is not in it. A rename is a deletion
  and an addition, and both paths are listed, because what names the old path has to move too.
- **Only literal text.** A document that describes the file in other words, a path written relative
  to the document's own folder, a glob outside a test file, a name built in code, or a name that is
  not distinctive is not found. It does not judge meaning: a document that names the path may need
  no change.
- **Suites that read its folder are a heuristic, and miss a whole-tree reader.** A suite that reads
  every tracked file (`git ls-files`, `os.walk` or `rglob` of the root) or a folder of one segment
  (`scripts/`, `_project-template/`) is not found: `scripts/test-support-runs.sh`, which reads every
  tracked file and refused a new script in 242.4, is not listed for it. One-segment folders are not
  searched because, on the engine, 25 of its 125 suites name `_project-template` whole, which would
  list up to 25 more for every template file. A path written through a variable it cannot resolve,
  a folder handed to a program (`python3 - "$PDIR"`), or a fixture that holds a real path also
  misleads it. Measured on the engine on 2026-12-02, every 15th tracked path (62): 56 have such
  suites, median 6 and at most 22 (the version reviewed first: median 11, at most 42). Of the 312
  listed under the default `--folder-cap 8`, judged by reading each line, 69 (22%) read the path
  when they run (the version reviewed first: 28 of 340, 8%); by evidence `root` 48 of 121, `plain`
  10 of 107, `weak` 0 of 60, `comment` 11 of 24 (one suite that reads the whole tree, whose comment
  happens to name `docs/_archive/`). The first listed reads the path for 21 of 56 paths (the version
  reviewed first: 1 of 57). Most misses are probe tests that hold `scripts/probes/` in a variable and
  pass it to a program that reads one named probe, and fixtures and messages that hold a folder.
- **No project map and no project tools** in this version: what a project's own map or impact tool
  knows is not used (not until cad-designer's own impact tool is measured). The one tool it loads is
  the distributed decision-guard, to judge the declaration as the commit guard will.
- **Only the five checks above.** The guard's artifact and secret check on every added file, and a
  project's own checks in `.claude/hooks/pre-commit.d/`, run on every commit and are not listed.
- It never writes a file, runs no check and opens no work.
