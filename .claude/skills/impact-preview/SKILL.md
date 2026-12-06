---
name: impact-preview
description: List, before the work, what else a change to given files or directories has to move, or where a name (an endpoint, a command) is used - the project's own skills and commands that name each file, the current documents and tests that cite it, the entry document's Operate and Rebuild rows, the documents registered for /update-progress Step 7, and which distributed check will look at it at commit - and which changed files nothing names; and, before the design, which existing parts a request should build on (router.py, the project's own .claude/router or word overlap). Advisory and read-only. Invoke before designing a request, with router.py; before changing files, to see what else must change with them; before a commit, with --staged; and in place of grepping the skills for a path by hand.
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

## Before the work: router.py

`impact_preview.py` answers once the files are chosen. `router.py` answers the question before
that: which existing parts of this project a request should build on, so the design starts from
them instead of beside them. It was added in the engine's phase 253, after cad-designer's sessions
of 2026-12-03 were measured never asking it before the design. Where the estate's session hooks are
installed they show its answer at a work request; run it by hand the same way:

```bash
python3 -I .claude/skills/impact-preview/router.py --goal "the request, in plain words"
python3 -I .claude/skills/impact-preview/router.py --json --goal-file -   # the request on stdin
python3 -I .claude/skills/impact-preview/router.py --members             # where the members are on this host
python3 -I .claude/skills/impact-preview/router.py --reachable <path>... --write-map --goal "<capability>"
python3 -I .claude/skills/impact-preview/router.py --ledger --days 14     # did the work build on what it named
```

Its block starts `router, request (<where the answer came from>; advisory): existing parts to build
on` and gives two lists, each under its heading and left out when it holds nothing:

- `tools that already do it:` the project's commands and skills (`.claude/commands/<name>.md`,
  `.claude/skills/<name>/SKILL.md`), the best three by default (`--tools N`). They come first, so a
  skill that already does the work is seen before a script that only holds the same words.
- `files to build on:` every other part, the best five by default (`--files N`).

Each part is a line `- <path> (<the request's words it holds>)`. Then `decisions it may touch: <id>
-> <home>` when there are any, and last the `impact_preview.py` line to run before changing a file.
When a listed part is a member's file (below), that line also names the run for a member's file,
`-C <its checkout> --checker-top . <its path there>`: run here on a member's path, `impact_preview.py`
finds nothing, which reads as an all-clear, and run in the member it would start the member's own
decision-guard; with `--checker-top` this project's tool reads the member and runs nothing of it.
It holds at most 1600 characters. When nothing matches it prints nothing. `-C <dir>` runs in another
checkout, and `--json` gives `tool`, `exit`, `source` (`project`, `overlap` or `none`), `router`,
`parts` (`path`, `words`, `score`, `kind`: `tool` or `file`, the tools first), `decisions` (`id`,
`home`), `members` (as `--members` gives them, below, each with `files`: how many of its tracked
files were read) and `text`. Exit `0` whenever it answered, `2` when it cannot run (not a git work
tree, bad arguments, a request file it cannot read). A reader that goes away before the answer is
not an error.

**Below the bar it is never empty, and a process goal is named.** When no part holds two distinct
words of a request of at least three words, the best three parts that hold one are shown under `near
misses, below the bar (...)` (`--json`: `near`; `parts` stays empty, `source` stays `none`). When at
least three of a request's words, and two fifths of them, are words of how the work is run
(`prototype`, `operator`, `task`, `lane`, `round`, `locally`, `approved`, a bare number such as a task
id) rather than of what it builds, a line under the first says so and asks for the capability in one
sentence (`--json`: `shape`). Measured on cad-designer's three station lanes of 2026-12-05 (mailbox
commit c6f9c2d2, the engine's phase 262): each recorded "nothing covers this", which dropped the
ranking where the right parts sat, and the sessions found them by hand in surveys of 15 and 31
minutes; a goal written as "Prototype of the drawing's layout logic ... by the operator's
instructions ... (task 33.65)" found nothing, and "arrange views, sections and details on drawing
sheets and dimension them" found the drawing composer first.

**State the goal as the capability.** Whoever writes a request, a helper's brief or a lane's goal
writes what the code will be able to do when it is done, in one sentence, before the process around
it (who asked, which task, where it runs). The router ranks words, and process words match the
project's process files, not its parts.

**What it named is kept, and the commit is compared with it.** With `--record` (or
`SYNDICATE_ROUTER_RECORD=1`, which the estate's session hooks set at every work request and helper
brief) an answer that named anything is added to `<git common dir>/syndicate-router-record.json`, the
last eight. The commit guard reads the newest one up to 12 hours old and prints one advisory line,
`router at commit (advisory): the router named ... ; this commit neither edits nor names any of
them`, when the commit changes something besides the record and edits none of the named files and no
line it adds names one (its path, file name, `folder/stem` or `folder.stem`, a skill's name). It never
refuses: building new is often right, and the line asks that the reason be said, in the commit or the
lane's record ("extends X", "builds new because ..."). It exists because one lane's plan promised to
reuse the railing pieces and clearance helpers, its code imported none of them, and every gate passed
since the router's record existed. A project that runs its own lanes runs `router.py --record --goal
"<the capability>"` at a lane's start.

**Nothing made is forgotten: the project's map, and the check at every progress update.** A part
the router cannot find from the request it serves is rebuilt beside itself by the next session that
never found it. So:

- **`.claude/router-map.json`**, at the project's top and tracked, maps capability words to parts:
  `{"version": 1, "entries": [{"words": "<capability words>", "parts": ["<tracked path>", ...],
  "added": "<YYYY-MM-DD>", "task": "<id>"}]}`. Word overlap counts an entry's words as words of each
  part's path (counted double); where the project's own `.claude/router` answers, an entry whose words
  the request holds two of adds its parts after the router's lines. An entry naming a path git does
  not track is said in every answer, and the map itself is never a part. A member's map is not read.
- **`router.py --reachable <path>... --goal "<capability>"`** says whether the router, asked that
  goal, lists each path (exit `3` if one is not); with `--write-map [--task <id>]` it adds an entry of
  the goal's capability words (no process word, no bare number) for the paths it does not reach and
  asks again. `/update-progress` Step 7b runs it at every task boundary on the files the task added,
  so the map is kept current by the sessions that make the parts, and records `router:` in the task's
  `verify_result`.
- **A mixed request is routed per ask.** When a request holds two or more list items (`-`, `*`,
  `1.`, `1)`) of three words or more, each is ranked on its own words and shown under `ask N:` with up
  to four parts (`--json`: `asks`); one bag of words from a mixed request dilutes every answer.
- **When nothing clears the bar, the words no file holds are named** (`no file holds: ...`, `--json`:
  `unfound`): the reader sees which words to restate.
- **The ledger.** The commit guard adds each commit's outcome to the newest answer of the record
  (built on what was named, or beside it), and `router.py --ledger [--days N]` sums the window: answers
  kept, covered, near misses only, commits after them built on and beside. `/update-progress` reports
  it at a session's close. It measures use, not presence.

Compared on 2026-12-06 with BMPSS's maintenance advisor (app-brm-manufacturing-products
`docs/mcp-fabric/maintenance-mcp`, an LLM-backed MCP connector with a curated knowledge base, five
chained tools and a ledger of evaluated runs): that advisor reasons better from a curated map but
answers in 15 to 44 s on request and drifts when its catalog is not kept; this router answers in under
2 s at every request from what git holds. The map gives a project the curated half without the drift,
because the session that makes a part writes its entry. BMPSS retired its automatic work emission on
2026-05-25 (the operator kept editing what it allocated), which is why this router stays advisory.

Where the answer comes from:

- **The project's own router**, when the project has one: an executable file `.claude/router` at its
  top. Nothing else declares it. It gets the request on stdin and runs at the project's top, under
  `--timeout` (15 s, after which it and everything it started are killed; also when `router.py` is
  ended by SIGTERM, SIGHUP or SIGINT, and on Linux the router itself, not what it started, when
  `router.py` is killed outright). Up to 12 non-blank lines of what it prints, each cut at 200
  characters, are the parts, in its order: a line whose first word is a command's or a skill's path
  goes under the tools, the others under the files. When it is not executable, exits non-zero, runs
  out of time, leaves a process holding its output or prints nothing, word overlap answers and the
  block's second line says `the project's router failed: <why>; word overlap instead`. What it
  printed on stderr is never in the block, since it can hold the request: its last line goes to
  `router.py`'s own stderr.
- **Word overlap** otherwise. The documents are the tracked files, this project's and its members'
  (below), without symbolic links, binary
  files (a NUL in the first 4 KB), files over 512 KB, anything under `_archive/`, `archive/`,
  `docs/handoff/`, `node_modules/` or `vendor/`, the workflow's own record at the project's top
  (`session_notes.md`, `progress.json`, `IMPLEMENTATION_PLAN.md`, `consult_notes.md`), a Codex
  adapter `.agents/skills/<name>/SKILL.md` whose `.claude/skills/<name>/SKILL.md` or
  `.claude/commands/<name>.md` is tracked beside it, and a byte-identical copy of a document already
  read (the same file name, size and bytes read; the first in path order is kept, so the engine's
  `_project-template/` mirrors do not take a second slot). A file the distribution delivers (a key of
  `files` in `.claude/distribution-manifest.json`, which `/distribute-defaults` writes as path to hash
  and source; a list of paths is read too; the manifest itself included) takes no file slot, being the
  estate's, not the project's; a delivered skill or command still ranks as a tool. A document's words are its path's, split
  on `/ _ - .` and at a lower-to-upper case change, and for a `SKILL.md` or a `.claude/commands/*.md`
  its name and frontmatter description, for any other file its first 1500 characters. A word is a
  lowercase run of letters and digits longer than one letter, not a stop word, an accented letter
  read without its accent (`stránky` is `stranky`). Each request word a document holds adds
  ln(N/df), doubled when the word is in its path; a tie goes to this project's document before a
  member's, then by path. **It answers only when one listed
  part holds at least two distinct words of the request**: a list resting on single shared words
  steers nothing, so then nothing is printed.
- **Governing decisions**, from `.claude/governing-decisions.json` (decision-guard's declaration): a
  decision is listed when a request word of four letters or more is a word of its id or of one of
  its homes' headings, shown with its first home (`path § heading`). When word overlap ran, a word
  held by more than a tenth of the documents (`session`, `project`, `first`, `list` on the engine)
  lists none. The operator's own words it records are not matched, because they are often about
  something else; a superseded decision is not listed.

**A manager's members are read too, and nothing of theirs runs.** Sessions start in a manager, and
its work lands in its members, which often keep no record, commit guard or router of their own. The
operator, 2026-12-03: "we never, or almost never start sessions in subbordinate repositories if
they have their orchestrator". Measured on vsb-157 that day: mitt-sparks-orchestrator (13 sessions in
14 days) and mcp-mitt-orchestrator (19), whose members have none of the three. So word overlap reads
the tracked files of every member that the `relations` block of this project's `progress.json`
declares (`PROJECT_CHARTER.md` § 14) and that this host holds:

- **Where a member is.** Its `path` under this project's top. Otherwise the folder named after the
  last segment of its origin, without `.git`, as written and then in lower case (as the estate names
  a clone): beside this project's top. When this checkout is a linked worktree (`git worktree add`,
  as a workflow's helper works in), its path under the main worktree's top and that folder beside
  it are looked at next, since an ignored nested member lives only in the main one. Last, that
  folder in the home folder. A folder counts only when it is the top of its own repository and its
  remote `origin` is the declared one, with https, ssh, the scp form, a trailing `.git` and letter
  case read as one. A member that declares no origin counts only at its path, inside the repository
  whose path it is (a symbolic link out of it does not count). A member found nowhere is skipped and
  counted, never an error.
- **How its files are read.** Under the same rules, each from the member's own top, and df and idf
  are over all the documents together. Its files are shown from this project's top: `<path>/<file>`
  inside it, `../<folder>/<file>` beside it, else the absolute path. Its commands and skills rank as
  tools. What its own `.claude/distribution-manifest.json` lists is not read at all: a member's
  default command, which its overlay can make differ from this project's, is the estate's copy, and
  the session runs its own.
- **A budget.** The members are read under one budget of 20,000 files and 32 MB in all, each found
  member in its turn given an equal share of what is left, so the first in the block cannot take it
  all; what one leaves unused goes on to the next. What the budget cuts is said as
  `(members: N files not read)`, before the decisions.
- **Time.** One git call in a member gets 1 s. Locating all the members gets 2 s, since the session
  hook gives `--members` 3 s; locating and reading them gets 6 s, since it gives `router.py` 15 s.
  A member git gives no answer for in time (a configuration include that blocks), or that the time
  leaves unlooked for, is listed not found; a found member whose files git cannot list in time (an
  index that blocks) is not read; a file the time leaves unread is cut. Each is said on stderr and in
  the block, as `(members: N files and K members not read)` (either half alone when the other is
  0), so this project's own answer always comes within the hook's bound.
- **Nothing of a member runs.** git runs there only to read its top, its configuration and its
  tracked files, with `core.fsmonitor` off and hooks pointed at `/dev/null`, because `git ls-files`
  runs a configured fsmonitor program otherwise. It inherits no `GIT_DIR`, `GIT_INDEX_FILE` or the
  like (set inside a git hook, they would point it at this project), and never looks for a
  repository above the member's folder (`GIT_CEILING_DIRECTORIES` is its parent, so an empty or
  broken `.git` does not have git read the repository around it). A member's `.claude/router`, its
  hooks and its scripts are never started. The project's own router is this project's alone.

`--members` prints where the members are, as one JSON object: `{"tool": "router", "exit": 0,
"members": [...]}`, in the block's order, each with `name`, `origin` (as declared, or null),
`relation`, `checkout` (absolute, or null), `found`, `nested` (its checkout lies inside this project)
and `has_guard`: its commit guard is armed, that is its `.claude/hooks/pre-commit` is an executable
file and its own `core.hooksPath` is `.claude/hooks`, as `/start-session` Step 0.5 sets it, or that
folder's absolute path. A guard that is there and not armed runs at no commit, and the setting does
not travel with a clone, so a hook that stands in for a missing guard must not skip it. It is the
one source a hook reads for where the members are. A member naming this project itself, and a
repeat, are left out.

Its limits, measured:

- **The assumption it rests on.** Code and text written by a model use standard terminology, which a
  later request repeats natively, so literal words find them and a map covers what they do not. The
  operator named it on 2026-12-06 for future assessment; the monthly practice review measures it
  (`config/practice-review-measures.json`, `router-shared-vocabulary`: the ledger's built-beside share,
  the words no file holds, how fast the map grows).

- **Word overlap is a floor.** Literal words only, no synonyms and no word forms (`bucket` does not
  match `buckets`). It is not the bar of the find-existing measurement of 2026-12-01
  (syndicate-playbooks-examples' `docs/find-existing-goals-2026-12.md`), which ranked the commands
  and skills alone by name and description: here the tools list ranks them by the whole project's
  word counts, under the two-word rule. Measured on 2026-12-03 with that measurement's 20 goals (each
  a request the operator typed, with the tool that already answered it; the fixture as read from
  the engine's commit `0ffbc53c`): the expected tool was in `tools that already do it` for **14 of
  20 over the engine's whole repository** (948 tracked files, a `_project-template/` path read as
  its root mirror), and for 12 of 20 in the goals' own trees (`_project-template/` alone, 88 files;
  the engine without it, 857), against the baseline's 14 of 20 in its top three. The two-word rule
  costs 3 of those 12 and 1 of the 14: without it, 15 and 15. A project that knows its own map
  better writes `.claude/router`.
- It answered in 0.15 to 0.3 s on the engine and in 1.2 to 1.6 s on a project of about 9,200
  tracked files, on every work request. On the engine's suite fixture, 2,000 tracked files took
  0.2 s of CPU time. As the manager of two members of 2,000 files each, all of them read, it took
  0.54 to 0.58 s of CPU time (2026-12-03). With five members whose git never answers (a
  configuration include that is a FIFO), `--members` answered in 2.0 s; with two whose index is a
  FIFO, the answer came in 3.0 s and the member after them was read (the suite's section 12).
- It writes no file but its own record, and that only with `--record`; it judges nothing and opens no work: what to build on is the session's call.

**At commit, the footprint comes by itself.** The commit guard (`.claude/hooks/pre-commit`) runs
`impact_preview.py --staged` at every commit it lets through and prints how many skills, documents
and tests cite a changed file but are not in the commit, and the five nearest of them; a project's
own `.claude/impact` answers there instead when it declares one (advisory: it never refuses, and it
gives up after `PRE_COMMIT_IMPACT_TIMEOUT` seconds, 20 by default).

**A member's file and a member's commit.** A member may hold no guard and no impact-preview of its
own, and its guard, when it has one, is often not armed. Where the estate's session hooks are
installed, they take where the members are from `router.py --members` (above): the first edit of a
member's file gets the same preview as this project's own, and a commit in a member whose guard did
not run (it has none, it is not armed, or the commit skipped it with `--no-verify`) gets the
footprint that guard would have printed, over every commit the call made there. Both come from this
project's own `impact_preview.py` over the member's checkout with `--checker-top` (below), so nothing
of the member runs. The project is the one the session started in: a `cd` into a member does not
make the member's router, impact-preview or anything else of it the session's.

## Two previews, not one

The preview is asked twice, and they answer different questions:

1. **At the plan, advisory.** Once the design names the files it will change, before any is changed:
   `impact_preview.py <the planned paths>` (a path that does not exist yet is read as a name). Its
   answer moves the other places into the plan, while that is still cheap.
2. **At the end, complete.** `--staged` or `--diff <base>` on what was actually changed, which the
   commit guard also prints by itself. This one can be recorded as the lane's evidence.

A project's gate that accepts only the complete one, as a merge gate that wants every changed file
listed, must not take it for the first. Measured in cad-designer's lanes of 2026-12-05: the preview
was recorded at hand-over, two minutes after the work was green, and the breakage it would have named
(a second stairs scope touching 10 shared test files) came as 29 failures at the end and 12 more at
the merge the next morning.

## Run it

```bash
python3 .claude/skills/impact-preview/impact_preview.py <path or name>...  # files you are about to change
python3 .claude/skills/impact-preview/impact_preview.py --staged           # what the commit records, from the index
python3 .claude/skills/impact-preview/impact_preview.py --diff origin/main # what the working tree changes against a commit
python3 .claude/skills/impact-preview/impact_preview.py --json -C <dir> <path>   # one JSON object, another checkout
```

`--cap N` (default 20) bounds the list of paths nothing names and each check's list of paths;
`--folder-cap N` (default 8) bounds each path's suites that read its folder. Each says how many it
withheld. `--checker-top <dir>` loads decision-guard from `<dir>`'s copy instead of the checkout's,
and runs git in the checkout with none of the programs its configuration names: `core.fsmonitor`
off, hooks at `/dev/null`, every filter driver without its clean, smudge and process programs (git
reads each file as it is), no `GIT_DIR` or the like inherited. Run over another repository
(`-C <member> --checker-top .`), the tool then runs none of its files: without it, `git ls-files`
runs a configured fsmonitor program and `--diff` a filter's clean program on a changed file.

The commit guard (`.claude/hooks/pre-commit`) also runs it, as `--staged --json`, at every commit it
lets through, and prints under `impact-preview at commit (advisory):` how many skills, documents and
tests cite a changed file and are not in the commit, by kind, then the five nearest, each with the
changed file it cites (the most leading folders shared first); past five, a last line gives the
command for the full list. A project that knows better what moves together declares `.claude/impact`,
an executable regular file at its top: the guard runs it from there with the commit's changed paths on
its stdin, one per line, and prints up to 12 lines of its answer instead; when it fails, runs past the
bound or prints nothing, one line says so and the default follows. It never refuses, and it is bounded
by `PRE_COMMIT_IMPACT_TIMEOUT` (default 20 s). The guard's own section says what it leaves out: the
project's record and the entry documents at the top, and a match by name alone where another file
of that name is at least as near.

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
  the distributed decision-guard, to judge the declaration as the commit guard will. This is
  `impact_preview.py`; `router.py` runs the project's own `.claude/router` when there is one (above),
  never a member's.
- **Only the five checks above.** The guard's artifact and secret check on every added file, and a
  project's own checks in `.claude/hooks/pre-commit.d/`, run on every commit and are not listed.
- It never writes a file, runs no check and opens no work.
