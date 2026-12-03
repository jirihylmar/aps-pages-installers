---
name: decision-guard
description: List this project's governing decisions and refuse live text that contradicts them - the operator's decisions declared in .claude/governing-decisions.json, each with one home per language, the wording it replaced, planted sentences that prove the refusal, what in the code enforces it and the dated mistake that broke it. Invoke at session start to list the decisions and what broke each one; before committing text that touches a decided subject; when the commit guard refuses with a decision-guard finding; and when the operator gives or restates a decision, to record it in the declaration in the same commit. A project with no .claude/governing-decisions.json is not affected - --check prints nothing and exits 0 (--list says it declares none).
---

# decision-guard

A **governing decision** is a decision of the operator's that other text in this project must not
contradict: how the work is routed, what is allowed where, what replaced what. The operator made it
once, with words and a date, and every executor after that works from it. The charter says recorded
decisions bind executors, not the operator (`PROJECT_CHARTER.md` § 3, *Protect operator attention*).
This skill gives that sentence a mechanism: a project declares its governing decisions in
`.claude/governing-decisions.json`, and the checker lists them, refuses live text that still carries
the replaced wording, and reports a decision's text copied out of its home.

## Why it exists

A decision agreed in one session was lost in a later one, and the operator had to repeat it. The
operator's own prompts said so about 55 times in at least 18 projects between November 2025 and
November 2026, as often in November 2026 as in June. The operator, 2026-11-30: *"we agree now and loose this
later. prevent this loss at all levels."* And the same day, in another project: *"i dont want any of
your excuses and repeat my decissions"*. A rule in prose did not stop it, because nothing said where
a decision lives and nothing refused the old wording when it came back.

## Run it

```bash
python3 .claude/skills/decision-guard/decision_guard.py --list            # the decisions, what broke each one
python3 .claude/skills/decision-guard/decision_guard.py --check           # the tracked files, as they are now
python3 .claude/skills/decision-guard/decision_guard.py --check --staged  # what the commit records
python3 .claude/skills/decision-guard/decision_guard.py --self-test       # the planted sentences only
python3 .claude/skills/decision-guard/decision_guard.py --json -C <dir>   # one JSON object, another checkout
```

Each finding is a block: a first line `<file>[:<line>]: <kind>: <decision id>: <what>` (no line for
a pointer finding or a home whose file or heading is missing), then the
homes to read, what to do, and for a contradiction or a copy how to change the decision instead.
Findings are sorted, so two runs over the same tree print the same bytes. A summary goes to stderr.
`--json` gives `findings` (each with `kind`, `path`, `line`, `decision`, `message`, `read`, `fix`
and, where they apply, `phrase`, `glob`, `sentence`, `home_path`, `home_line`, `supersede`),
`decisions`, `files_checked`, `binary_not_read`, `scope`, `not_checked` and `exit`; with no
declaration it still prints one object, with `declared` false.

| Exit | Meaning |
|---|---|
| `0` | Nothing contradicts. Also when the project has no declaration: `--check` prints nothing then (with `--json`, its one object), and `--list` one line saying it declares none. |
| `1` | A contradiction, a copy, a pointer, home, live-glob or `enforced_by` problem, or a failed self-test. |
| `2` | **NOT CHECKED**: the declaration is not valid JSON, not version 1, or a field is missing or wrong (each problem on its own line); the declaration is a symbolic link; not a git work tree; git failed; a file it read could not be read or is not UTF-8 text; a defect in the checker. The findings for the rest are still printed. **Never read as clean**: the commit guard refuses on it. |

## The findings, and what to do about each

| Kind | What it found | What to do |
|---|---|---|
| `contradiction` | A refused phrase in a live file: the wording the decision replaced. | Rewrite the text so it agrees with the decision. If the operator has changed the decision, supersede it (below), in the same commit as the text. |
| `copy` | A sentence of 60 or more characters (after normalizing) from a home's section, also in another live file outside that decision's homes. Both paths and lines are given. | A decision is written in full in one home per language. Replace the copy with a pointer that names the home heading, or say what that file needs in other words. |
| `pointer` | A file in `pointers` that names none of the decision's home headings, or is not there. | Name the home (`<path> § <heading>`), or correct `pointers`. |
| `home` | A home file that is not there, has no Markdown heading (`#` to `######`) with the declared text, or has that heading more than once (both lines are named; neither is chosen). | Correct the heading in the file or in the declaration, make it unique, or write the home. |
| `live` | A `live` glob that matches no tracked file, or only files `exempt` takes out, so it checks nothing: a typo, or the wrong case. Reported at the declaration's line. | Correct the glob, or take it out. |
| `enforced_by` | Neither a tracked path that exists nor `none: <reason>`. | Name the tracked file in the code that enforces the decision, or write `none:` and why nothing can. |
| `self-test` | An `old` sentence with no refused phrase in it, or a `new` sentence with one. | The planted sentences prove the refusal works: add the phrase the old wording uses to `refused`, correct the sentence, or narrow a phrase that also matches the agreed wording. |

## The declaration: `.claude/governing-decisions.json`

The project owns this file and writes it in its own words.

```json
{
  "version": 1,
  "decisions": [
    {
      "id": "dev-first",
      "words": "the operator's words, verbatim",
      "date": "2026-11-30",
      "record": "session_notes.md, the entry that records the decision",
      "homes": [
        {"lang": "en", "path": "CLAUDE.md", "heading": "Dev first, production only after approval"},
        {"lang": "cs", "path": "docs/postupy.md", "heading": "Nejdřív dev, ostré stránky až po vašem schválení"}
      ],
      "pointers": ["docs/dev/process.md"],
      "refused": ["deploy straight to production", "rovnou na ostré"],
      "old": ["We deploy straight to production after the build.", "Změny nasazujeme rovnou na ostré stránky."],
      "new": ["Every change goes to the development site first.", "Změny jdou nejdřív na vývojové stránky."],
      "live": ["CLAUDE.md", "AGENTS.md", "**/README.md", "docs/**/*.md"],
      "exempt": ["docs/_archive/**", "docs/handoff/**"],
      "enforced_by": "tools/promote.py",
      "broke_by": "2026-11-30: the coordinator described the long job after approval after the new model was agreed"
    }
  ]
}
```

| Field | Required | What it holds |
|---|---|---|
| `version` | yes | `1`. |
| `docs_budget` | no | The number of canonical documents the project means to keep. |
| `id` | yes | Stable and unique: letters, digits and `-`. |
| `words`, `date` | yes | The operator's words, verbatim, and the day they were given (`YYYY-MM-DD`). |
| `record` | yes | Where the decision is recorded in full, such as the session notes entry. |
| `homes` | yes, one or more | One per language: the file, and the heading under which the decision is written in full. |
| `pointers` | no | Files that must name a home heading, so a reader is sent to the home. |
| `refused` | yes, one or more | Literal phrases of the replaced wording, each refused in live text. |
| `old`, `new` | yes, one or more each | Planted sentences: every `old` one must contain a refused phrase, no `new` one may. |
| `live`, `exempt` | `live` yes | Path globs over the tracked files: what is scanned, and what is history or delivered text. |
| `enforced_by` | yes | A tracked path in the code that enforces the decision, or `none: <reason>`. |
| `broke_by` | yes | The dated mistake that broke the decision. `--list` prints it, so the next session reads it. |
| `supersedes` | no | The id of the decision this one replaces. That one is no longer enforced. |

The declaration itself is never scanned. A key written twice in one object is refused (`2`), because
JSON keeps only the last and the first would be lost silently. Unknown keys are ignored.

**Globs.** `**` as a whole segment spans directories, none included (`**/README.md` matches
`README.md` too); `*` and `?` stay within one segment and match a leading dot; matching is
case-sensitive. A directory is written `dir/**`. Put history in `exempt`: the session notes, dated
records, archives and hand-offs that quote the old wording on purpose. A home is scanned like any
live file, so it says what was replaced in other words; the old wording verbatim stays in the record.

## Matching

Text is compared in lower case, in Unicode NFC (an accented letter typed either way is the same),
without the Markdown emphasis characters, and with all whitespace, line breaks and non-breaking
spaces included, collapsed to one space. So a phrase split over two lines or wrapped in `**bold**`
is still found, and `Ostré` matches `ostré`. A finding reports the original line where the match
starts.

- **Emphasis.** Every `*` is removed. A run of `_` is removed unless it sits between two letters or
  digits: `_x_` and `__x__` lose it, an identifier like `dev_first` keeps it, so removing emphasis
  never joins two words into a new one. Backticks are kept: write a refused phrase as the text has it.
- **A phrase matches whole words**: no letter, digit or `_` directly before it or after it, so
  `push to main` is not found in `push to maintenance`, nor `ostré stránky` in `neostré stránky`.
  A phrase that **ends in `*`** is a stem: the text may go on after it, so `ostré stránk*` finds
  `ostré stránky` but not `ostrých stránkách`. Write a phrase without emphasis; a `*` anywhere
  else is removed as emphasis is. The self-test matches the same way.
- **Block quotes.** A leading `>` marker is dropped from every line, so a quote wrapped over two
  lines reads as one.
- **Sentences** for the copy check end at `.`, `!` or `?` followed by a space or the end, and also
  at a blank line, a heading, a list item's marker (`-`, `+`, `*`, `1.` or `1)` followed by a
  space; the marker is dropped, so an item without a final period is still its own sentence), a
  change of quote depth, a thematic break (`***`, `---`), and each table cell. Fenced code in a
  home is not read as sentences, so a command shown there and in a README is not a copy. A sentence
  is found in another file as a substring of its text. The home's headings are not sentences, so a
  pointer that names the heading is never a copy.
- **A home's section** runs from its heading line to the next heading of the same or a higher level,
  headings inside fenced code not counted. Only `#` headings are read.
- **Text is UTF-8.** A file it reads that is in another encoding (cp1250, UTF-16 as Windows
  PowerShell 5 writes it) is **NOT CHECKED**, with its line and byte where it has them (UTF-16 has
none): save it as UTF-8. A live file
  holding a NUL byte is binary: it is not read, not counted as checked, and named in the summary,
  which the commit guard prints as a note.

## Where it reads

- **`--check`** reads the files git tracks (`git ls-files`), their content as it is in the working
  tree, and the declaration from the working tree: what this checkout says now, staged or not. An
  untracked file is not read.
- **`--check --staged`** reads the index, as the commit will record it: the declaration as staged,
  and the staged content of each file. It reports only what the commit adds, changes or deletes (a
  copy or a pointer when either of its files is in the commit, so a commit that changes a home reads
  all of that decision's live files); a change that is only in the working tree is not reported.
  When the declaration itself is staged, the whole index is checked, because a new or changed
  decision applies to text already there, and a live glob that matches nothing is reported then. A
  failed self-test is always reported. An unmerged path is not read; git does not commit one.
- **`--self-test`** and **`--list`** read the declaration only, and need no git.

## When the operator gives or restates a decision

Record it in the declaration in the same commit as the text that states it, not only in the session
notes. Choose its home, the heading where it is written in full, one per language; add the
operator's words and date and where they are recorded; add the phrases of the wording it replaces;
plant at least one old and one new sentence; name what in the code enforces it, or `none:` and why;
and write what broke it, dated. A restated decision is the clearest signal: the operator had to say
it twice. Then run `--check` and turn every other statement of it into a pointer to the home.

## Changing a decision

Recorded decisions bind executors, not the operator. Only the operator's new words change one, and
they go into the declaration **in the same commit as the text**, in one of two ways:

- a new entry whose `supersedes` names the old one's id, with the new words, date, home and refused
  phrases. The old entry stays, listed as superseded and no longer enforced; or
- the old entry rewritten with the new words and date.

Every refusal says this, with the decision's id. Never change a decision to get a commit through.

## Who runs it

- **`/start-session`** runs `--list` in its Step 1 where the declaration exists, so a session starts
  knowing the decisions and what broke each.
- **The commit guard** (`.claude/hooks/pre-commit`) runs `--check --staged` under `python3 -I`
  whenever the index the commit records holds the declaration, staged in that commit or tracked
  before it (git's temporary index under `git commit -- <path>`), bounded by
  `PRE_COMMIT_DECISION_GUARD_TIMEOUT` seconds (60 by default) where `timeout` exists, which ends the
  checker's whole process group. It refuses the commit on `1` with the checker's summary of findings,
  printing the findings, and as NOT CHECKED on `2`, on `1` without that summary (the checker itself
  failed), on any other exit, on running out of time (saying how to run the check by hand), and when
  the declaration is there but `decision_guard.py` is not. It refuses a commit that removes the
  declaration HEAD holds, deleted or untracked with `git rm --cached`: only the operator's words
  remove a decision, and a ruling of theirs that the project keeps none leaves the file with an empty
  list (`{"version": 1, "decisions": []}`), their words and date in the message. It notes, never refuses, a declaration in the
  checkout that git does not track, and a live file the checker skipped as binary, printing its
  summary. With no declaration in HEAD, the index or the checkout it runs nothing and prints nothing.
  With no `python3` it lets the commit through, as it does for docs-check, and notes that the
  decisions were not checked. It runs only where git runs a pre-commit hook: `git commit`, and a
  conflicted merge, cherry-pick or revert concluded by `git commit` or `--continue`. A clean merge, a
  fast-forward, a clean cherry-pick or revert, a rebase, `git am` and a pull request merged on the
  server bring text in unchecked: run `--check` after them.
- **`/update-progress`** records a decision the operator gave or restated in the declaration, in the
  same commit: its session notes' *Key Decisions Made* says so.

## What it does not do

- **No regular expressions, no state markers, no scan of `progress.json`, and it never runs a
  project's own test.** Version 1 matches literal phrases and planted sentences only, until a second
  project needs more. A project's own guard test stays its own.
- **It does not understand a paraphrase.** Only the declared phrases are refused. Plant the old
  wording you meet as an `old` sentence and add its phrase to `refused`.
- **It never writes a file.** It reads the declaration and git.
- **A project without a declaration is not affected**: `--check` prints nothing and exits `0`; `--list`
  says it declares none.

## Related skills

- `/docs-check`: the same idea for `docs/`, at the same commit.
- `/progress-check`: the record of the work, checked at the same commit.
