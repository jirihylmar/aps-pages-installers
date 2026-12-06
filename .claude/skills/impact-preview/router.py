#!/usr/bin/env python3
"""router: before the work, the parts of this project a request should build on.

WHY THIS EXISTS. On 2026-12-03 cad-designer's sessions were measured on vsb-147: none of them asked
which existing parts a request should build on before designing, and the impact preview fired only
at a file's first edit, after the design was done (the engine's phase 253, from the operator's word
"of course you need to add and correct it with ALL PROJECTS"). This tool answers that question for
any project, from a request in plain words, so a hook can show the answer at every work request
without anyone remembering to ask. It is advisory: nothing depends on its answer, and it writes no
file but its own record, and that only when asked (RECORD below).

WHY IT NEVER ANSWERS EMPTY WHEN SOMETHING RANKED, AND WHY IT RECORDS. On 2026-12-05 cad-designer's
station ran a router in 3 of 3 lanes and it steered none of them (its finding, mailbox commit
c6f9c2d2, the engine's phase 262): each answer was "nothing covers this" and dropped the ranking, in
which the right parts sat; the goals were written as process ("prototype ... by the operator's
instructions ... task 33.65"), and re-phrased as a capability the same router answered; and nothing
compared what the router named with what the change then edited or imported. So below the bar it
shows the best few as near misses (NEAR), it says when a request reads as process rather than as a
capability (SHAPE), and with --record it keeps what it named, which the commit guard compares with
the commit (RECORD).

WHY IT READS THE MEMBERS. The same day the operator: "we never, or almost never start sessions in
subbordinate repositories if they have their orchestrator". Measured on vsb-157: mitt-sparks-
orchestrator (13 sessions in 14 days) and mcp-mitt-orchestrator (19) are where the sessions start,
and their work lands in members (mitt-sparks-build, mitt-sparks-monitor beside them, mcp-mitt-
databridge inside one) that keep no record, no commit guard and no router of their own. A router
that read only the session's own repository never ranked the files the work was about. So the
documents are this repository's and its members' (MEMBERS below), and nothing of a member runs.

USAGE
  python3 -I router.py [-C DIR] [--json] [--tools N] [--files N] [--timeout S] [--record] (--goal TEXT | --goal-file FILE)
  python3 -I router.py [-C DIR] --members
    --goal-file -   reads the request from stdin
    --tools N       how many skills and commands word overlap lists (default 3)
    --files N       how many other files word overlap lists (default 5)
    --timeout S     how long the project's own router may take, in seconds (default 15)
    --members       prints where this repository's members are on this host, as one JSON object
                    (MEMBERS below), and nothing else: no request is read and nothing is ranked
    --record        keeps what the answer named (RECORD below); so does SYNDICATE_ROUTER_RECORD=1 in
                    the environment, which the estate's session hooks set (an older router.py ignores it)

NEAR. When word overlap answers nothing because no part holds two distinct words of the request, and
  the request holds at least NEAR_REQUEST_WORDS distinct words, the best NEAR parts that hold one are
  shown under "near misses, below the bar ...:" instead of an empty answer, tools first. --json gives
  them as "near" (the shape of "parts"); "parts" stays empty and "source" stays "none".
SHAPE. When at least PROCESS_MIN of the request's distinct words, and
  PROCESS_SHARE of them, are words of how the work is run (PROCESS: prototype, operator, task, lane,
  round, locally, a bare number such as a task id ...) rather than of what it builds, one line under
  the first says so and asks for the capability in one sentence, whether or not anything cleared the
  bar: a process goal clears it on process words (operator, task, run), which steers nothing. --json gives it as "shape": {"process": [words],
  "share": n} or null.
RECORD. With --record (or SYNDICATE_ROUTER_RECORD=1) an answer that named anything (parts or near
  misses) is added to <git common dir>/syndicate-router-record.json, the last RECORD_KEEP answers, each
  {"at" (UTC, ISO 8601), "epoch", "goal" (its first RECORD_GOAL characters), "source", "parts",
  "near" (paths)}, written whole and renamed into place. A record it cannot write is said on stderr and
  changes nothing else. The commit guard reads the newest one (.claude/hooks/pre-commit, its section
  "router at commit").

THE ANSWER is two lists: "tools that already do it:", the project's commands and skills
(.claude/commands/<name>.md and .claude/skills/<name>/SKILL.md, under any folder, the members' too),
and "files to build on:", every other part. Tools come first, so a skill that already does the work
is seen before a script that merely holds the same words.

MEMBERS (PROJECT_CHARTER.md § 14). They are what the "relations" block of this repository's
  progress.json declares, read from the working tree (version 1, at most 100 members, each with a
  relation word and an origin or a path; a path that is absolute or holds a ".." segment is no
  path), less a member that names this repository's own origin and a repeat. A member's checkout on
  this host is, in this order: its "path" under this repository's top; the folder named after the
  last segment of its origin (".git" left off; the letters as written, then in lower case, as the
  estate's repo_of() names a clone) beside this repository's top; and, when this repository is a
  linked worktree (git worktree add), its path under the main worktree's top and that folder beside
  it; last that folder in the home folder. A folder counts only when it holds .git, is the top of
  its own repository (git never looks above it: GIT_CEILING_DIRECTORIES is its parent) and, for a
  member with an origin, its remote "origin" is the declared origin, compared as the estate's norm()
  compares (https, ssh and the scp form, a trailing .git and letter case read as one); a member that
  declares no origin counts at its path alone, and only inside the repository whose path it is. A
  member found nowhere is skipped and counted, never an error. Nothing of a member runs: git runs in
  it only to read its top, its configuration and its tracked files, with core.fsmonitor off, hooks
  pointed at /dev/null (git ls-files runs a configured fsmonitor program otherwise) and no GIT_DIR or
  the like inherited, and its .claude/router, its hooks and its scripts are never started.
  TIME. A git call in a member gets 1 s; locating all of them gets 2 s (the session hook gives
  --members 3 s), locating and reading them 6 s (it gives router.py 15 s), both from the start of
  the locating. A member git gave no answer for in time, or that the time left unlooked for, is
  listed not found; a found member whose files git could not list, or not in time, is not read; a
  file the time leaves unread is cut. Each is said on stderr, and in the text as "(members: N files
  and K members not read)" (either half alone when the other is 0), so the session repository's
  own answer always comes within the hook's bound.
  --members prints {"tool": "router", "exit": 0, "members": [...]}, each member {"name" (the folder
  name looked for, the letters as declared, or its path's last segment), "origin" (as declared, or
  null), "relation", "checkout" (the absolute path, symbolic links resolved, or null), "found",
  "nested" (its checkout lies inside this repository), "has_guard" (its commit guard is armed: its
  .claude/hooks/pre-commit is an executable file and its own core.hooksPath, from any scope git
  reads but the command line, is .claude/hooks as /start-session sets it, or that folder's absolute
  path; a guard that is there and not armed runs at no commit)}, in the block's order: the session
  hooks' one source for where the members are.

WHERE IT COMES FROM
  1. The project's own router, when it declares one: an executable regular file .claude/router at
     the project's top. It is run with the request on stdin (a newline added when the request has
     none), its working directory the project's top, under --timeout; its whole process group is
     killed when time runs out, and when router.py itself is ended by SIGTERM, SIGHUP or SIGINT; on
     Linux the router (not what it started) is also killed when router.py dies by any signal. Up to
     12 non-blank lines of its stdout, each cut at 200 characters, are the parts, in its order: a
     line whose first word is a command's or a skill's path is a tool, any other line a file. When it
     is not executable, cannot start, exits non-zero, times out, leaves a process holding its output
     or prints nothing, word overlap answers instead and the text says why. What it printed on its
     stderr never enters the text (it could hold the request): its last line goes to router.py's own
     stderr.
  2. Word overlap, the fallback. The documents are the tracked files (git ls-files) read from the
     working tree, this repository's and then each found member's in the block's order, each
     repository under the rules below read from its own top. A member's file is shown from this
     repository's top: "<path>/<file>" inside it, "../<folder>/<file>" beside it, else its absolute
     path. A file a member's own .claude/distribution-manifest.json lists is not read at all, a
     delivered command or skill included: it is the estate's copy, and the session runs its own.
     The members' files are read under one budget, 20,000 files and 32 MB in all, each found member
     in its turn given an equal share of what is left (what it leaves unused goes on to the next);
     what the budget or the time cuts is said in the text as "(members: N files not read)". The
     documents leave out symbolic links, a file over 512 KB, a binary file (a NUL in its first
     4 KB), anything under _archive/, archive/, docs/handoff/, node_modules/ or vendor/, the
     workflow's own record at the project's top (session_notes.md, progress.json,
     IMPLEMENTATION_PLAN.md, consult_notes.md), a Codex adapter .agents/skills/<name>/SKILL.md whose
     .claude/skills/<name>/SKILL.md or .claude/commands/<name>.md is tracked beside it (under the
     same folder: it says what that file says), and a copy of a document already read (the same file
     name, size and bytes read; the first in path order is kept, so the engine's _project-template/
     mirrors take no second slot). A document's words are those of its path, split on / _ - . and
     at a lower-to-upper case change, plus for a SKILL.md or a .claude/commands/*.md its name and
     frontmatter description, and for any other file its first 1500 characters. A word is a
     lowercase run of a-z and 0-9 longer than one letter, not a stop word (the find-existing
     baseline's list), an accented letter read as the letter without its accent (stranky =
     stránky). Score: the sum, over the distinct request words a document holds, of ln(N / df)
     (N documents, df of them holding the word), doubled when the word is in its path. Ranked by
     score, ties to this repository's document before a member's, then by path; a score of 0 is no
     match. The best --tools commands and skills and the best
     --files other documents are the answer, but only when one of them holds at least 2 distinct
     request words: an answer resting on single shared words is no answer, and nothing is printed.
     This is not the find-existing baseline (the engine's docs/find-existing-goals-2026-12.md), which
     ranked the commands and skills alone, by name and description: here the tools list ranks them
     by the whole project's word counts, under the two-word rule. Measured on 2026-12-03 with that
     record's 20 goals (the fixture of the engine's commit 0ffbc53c), the tools list held the
     expected tool for 14 of 20 over the engine's whole repository and for 12 of 20 in the goals' own
     trees, against the baseline's 14 of 20 in its top three; without the two-word rule, 15 and 15.
  Governing decisions: from .claude/governing-decisions.json (decision-guard's declaration), a
  decision is listed when a request word of four letters or more is a word of its id or of one of
  its homes' headings, the decision's own title (the operator's verbatim words are left out: they
  are often about something else); it is shown with its first home. When word overlap ran, a word
  held by more than a tenth of the documents (session, project, first, list) lists none. A decision
  another one supersedes is not listed.

OUTPUT. Text: the block a session sees, at most 1600 characters, or nothing when nothing matches.
  Its first line is "router, request (<the project's own router .claude/router | word overlap>;
  advisory): existing parts to build on"; then "tools that already do it:" and "files to build on:",
  each followed by its parts as "- <path> (<the request's words it holds>)" and left out when it has
  none; "(members: N files not read)" before the decisions when the members' budget or time cut
  any; the last line names impact_preview.py, and when a listed part is a member's file (its path
  starts with "../" or "/", or with a found nested member's "<path>/") it also names the run for a
  member's file: -C <its checkout> --checker-top . <its path there>, which runs nothing of the
  member. --json
  prints one object: tool, exit, source ("project", "overlap" or "none"), router (".claude/router"
  when the project has one, else null), parts (path, words, score, kind "tool" or "file"; tools
  first), decisions (id, home), members (as --members gives them, each with "files": how many of its
  tracked files were read, 0 when word overlap did not run; [] for a blank request) and text.

EXIT 0 answered, also when nothing matches; 2 cannot run (not a git work tree, bad arguments, a
  request file that cannot be read, or a defect in the tool, in one line).
"""

import argparse
import hashlib
import json
import math
import os
import re
import signal
import stat
import subprocess
import sys
import time
import unicodedata
from urllib.parse import urlsplit

PROG = "router"
TOOLS = 3                    # commands and skills word overlap lists
FILES = 5                    # other files word overlap lists
TIMEOUT = 15.0
TEXT_CAP = 1600
ROUTER_REL = ".claude/router"
ROUTER_LINES = 12            # lines of the project router's stdout that become parts
ROUTER_LINE_CAP = 200        # characters kept of each of them
MAX_BYTES = 512 * 1024       # a larger file is not a document
BINARY_PROBE = 4096          # a NUL in this many first bytes makes a file binary
FIRST_CHARS = 1500           # characters of an ordinary file that count
LINE_WORDS = 6               # matched words shown on a part's line
MIN_WORDS = 2                # distinct request words one listed part must hold for an overlap answer
NEAR = 3                     # near misses shown when nothing clears the bar
NEAR_REQUEST_WORDS = 3       # distinct words a request needs before near misses are shown
PROCESS_MIN = 3              # process words a request needs before the shape line is shown
PROCESS_SHARE = 0.4          # and their share of its distinct words
RECORD_NAME = "syndicate-router-record.json"
RECORD_KEEP = 200            # answers kept in the record (the ledger reads them)
MAP_REL = ".claude/router-map.json"   # the project's map: capability words that reach its parts
MAP_MAX = 2000               # entries read from the map
ASKS_MAX = 6                 # asks of a mixed request routed one by one
ASK_MIN_WORDS = 3            # distinct words a list item needs to count as an ask
ASK_PARTS = 4                # parts shown under each ask
ASK_RE = re.compile(r"^\s*(?:[-*\u2022]|\d{1,2}[.)])\s+(\S.*)$")
RECORD_GOAL = 300            # characters of the request kept
DECISION_WORD_MIN = 4        # a request word this long or longer can touch a decision
DECISION_DF_MAX = 0.1        # a word held by more than this share of the documents touches none
DECISIONS_CAP = 400          # characters of the decisions line
NOTE_CAP = 160               # characters of the reason a project router failed
STDERR_CAP = 200             # characters of the project router's last stderr line passed on
MEMBER_FILES = 20000         # files of the members read in all, at most
MEMBER_BYTES = 32 << 20      # bytes of them read in all, at most
MEMBERS_MAX = 100            # members carried, as the charter's reader carries them (§ 14)
RECORD_MAX = 64 << 20        # a larger progress.json declares no members here
# The members' time, so the session's own answer comes within the hooks' bounds whatever a member does
# (a configuration include that blocks, an index git cannot open): one blocked git call cost 30 s.
MEMBER_GIT_TIMEOUT = 1.0     # seconds one git call in a member may take
FIND_SECONDS = 2.0           # seconds to locate all the members (the session hook gives --members 3 s)
MEMBER_SECONDS = 6.0         # seconds to locate and read them (it gives router.py 15 s at most)
# git in a member runs none of the programs its configuration names: git ls-files runs a configured
# core.fsmonitor program (measured with git 2.43 on 2026-12-03), and no hook is to run either.
MEMBER_GIT = ("-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null")
# Where git would be told to look instead of the folder it is given: never inherited into a member.
GIT_PLACE = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
             "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_PREFIX")
SCP = re.compile(r"^(?:[^@/\s]+@)?([^:/\s]+):(.+)$")
SKIP_SEGMENTS = {"_archive", "archive", "node_modules", "vendor"}
RECORDS = {"session_notes.md", "progress.json", "IMPLEMENTATION_PLAN.md", "consult_notes.md", MAP_REL}
HEAD = "router, request (%s; advisory): existing parts to build on"
LABEL_PROJECT = "the project's own router .claude/router"
LABEL_OVERLAP = "word overlap"
TOOLS_HEAD = "tools that already do it:"
ASK_HEAD = "ask %d: %s"
ASK_NONE = "- (no part holds two of its words)"
NOFOUND_LINE = "no file holds: %s"
MAP_STALE_LINE = "the project's map names %s git does not track: %s"
NEAR_HEAD = ("near misses, below the bar (nothing holds two words of the request; each holds one,"
             " read them before building new):")
SHAPE_LINE = ("the request reads as how the work is run (%s), not as what it builds: state the goal as"
              " the capability, in one sentence, and route it again")
# Words of how work is run rather than of what it builds (cad-designer's lane goals, 2026-12-05). A bare
# number (a task id such as 33.65) counts too. Kept short: a word here is never a capability anywhere.
PROCESS = set("""
prototype prototypes prototyping operator operators instruction instructions task tasks phase phases
lane lanes round rounds session sessions locally approved approval run runs step steps draft drafts
handoff ticket tickets sprint iteration iterations pilot poc spike trial attempt outside per wip todo
followup follow
""".split())
FILES_HEAD = "files to build on:"
TAIL = "Before changing a file: python3 .claude/skills/impact-preview/impact_preview.py <path>"
# When a member's file is listed: impact_preview.py run here on it finds nothing, which reads as an
# all-clear, and run in the member it would start the member's own decision-guard. With --checker-top
# this project's tool reads the member and runs nothing of it (its git included).
TAIL_MEMBER = ("Before changing a file: python3 .claude/skills/impact-preview/impact_preview.py <path>, or for a"
               " member's file -C <its checkout> --checker-top . <its path there>")
COMMAND_RE = re.compile(r"(?:^|/)\.claude/commands/([^/]+)\.md$")
TOOL_RE = re.compile(r"(?:^|/)\.claude/(?:commands/[^/]+\.md|skills/[^/]+/SKILL\.md)$")
ADAPTER_RE = re.compile(r"^((?:.*/)?)\.agents/skills/([^/]+)/SKILL\.md$")
DEATH_SIGNALS = (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)

# The stop words of the find-existing baseline (scripts/find-existing-baseline.py, removed with it in
# the engine's commit 6ff713c7; read at deeafd63), kept word for word so the two match alike.
STOP = set("""
a about after again all also am an and any are as at be been before being both but by can could
did do does doing done each either every for from had has have having here how i if in into is it its
just may me might more most my no nor not now of on once only or other our out over own same should so
some still such than that the their them then there these they this those through to too up very was
we were what when where which while who whom why will with would yes yet you your
don doesn didn isn aren wasn weren won wouldn shouldn couldn hasn haven hadn ll ve re
""".split())


class CannotRun(Exception):
    pass


CUT = "cut"                  # read_document's answer when the members' budget is spent


def fold(text):
    """Lower case, an accented letter read as the letter without its accent."""
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", fold(text)) if len(w) > 1 and w not in STOP]


def path_words(path):
    """A path's words: split on / _ - . and where a lower case letter or digit meets an upper case one."""
    split = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", path)
    split = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", split)
    return set(words(split))


def kind_of(path):
    """"tool" for a command or a skill (the find-existing baseline's documents), else "file"."""
    return "tool" if TOOL_RE.search(path) else "file"


def description(text):
    """The frontmatter description, folded onto one line (the baseline's reading)."""
    text = text.lstrip("﻿").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        return ""
    out, on = [], False
    for line in m.group(1).split("\n"):
        if re.match(r"description:", line):
            on = True
            out.append(line.split(":", 1)[1].strip().lstrip(">|").strip())
        elif on and (line.startswith(" ") or line.startswith("\t")):
            out.append(line.strip())
        elif on:
            break
    return " ".join(out).strip().strip("'\"")


def git(top, *args):
    try:
        r = subprocess.run(["git", "-C", top] + list(args), capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CannotRun("git %s: %s" % (args[0], exc))
    if r.returncode != 0:
        why = r.stderr.decode("utf-8", "replace").strip().splitlines()
        raise CannotRun("git %s: %s" % (args[0], why[-1] if why else "exit %d" % r.returncode))
    return r.stdout


def project_top(cwd):
    if not os.path.isdir(cwd):
        raise CannotRun("%s is not a directory" % cwd)
    try:
        r = subprocess.run(["git", "-C", cwd, "rev-parse", "--is-inside-work-tree", "--show-toplevel"],
                           capture_output=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CannotRun("git rev-parse: %s" % exc)
    out = r.stdout.decode("utf-8", "replace").split("\n")
    if r.returncode != 0 or not out or out[0] != "true" or len(out) < 2 or not out[1]:
        raise CannotRun("%s is not inside a git work tree" % cwd)
    return out[1]


def skipped(path):
    if path in RECORDS:
        return True                         # the workflow's own record, at the project's top
    segs = path.split("/")[:-1]
    if SKIP_SEGMENTS.intersection(segs):
        return True
    return any(segs[i] == "docs" and segs[i + 1] == "handoff" for i in range(len(segs) - 1))


def adapter_twin(path, tracked):
    """True for a Codex adapter whose canonical skill or command is tracked under the same folder."""
    m = ADAPTER_RE.match(path)
    if not m:
        return False
    prefix, name = m.group(1), m.group(2)
    return (prefix + ".claude/skills/" + name + "/SKILL.md") in tracked \
        or (prefix + ".claude/commands/" + name + ".md") in tracked


def read_document(top, path, budget=None):
    """(the text whose words count for this tracked path, what makes it a copy of another), or None
    when it is no document, or CUT when the budget (a member's file) has no room for it. Two
    documents are copies when they have the same file name, the same size and the same bytes read
    (a whole SKILL.md or command; an ordinary file's first 6000 bytes)."""
    full = os.path.join(top, path)
    try:
        st = os.lstat(full)
    except OSError:
        return None                         # deleted in the working tree, or unreadable
    if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_BYTES:
        return None                         # a symbolic link, a submodule, or too large
    whole = os.path.basename(path) == "SKILL.md" or COMMAND_RE.search(path)
    want = st.st_size if whole else min(st.st_size, max(BINARY_PROBE, FIRST_CHARS * 4))
    if budget is not None and not budget.take(want):
        return CUT
    try:
        with open(full, "rb") as fh:
            data = fh.read() if whole else fh.read(max(BINARY_PROBE, FIRST_CHARS * 4))
    except OSError:
        return None
    if b"\0" in data[:BINARY_PROBE]:
        return None
    copy = (os.path.basename(path), st.st_size, hashlib.sha1(data).digest())
    text = data.decode("utf-8", "replace")
    if whole:
        m = COMMAND_RE.search(path)
        name = m.group(1) if m else os.path.basename(os.path.dirname(path))
        return name + " " + description(text), copy
    return text[:FIRST_CHARS], copy


class Clock(object):
    """The members' time, from the start of locating them: FIND_SECONDS to locate them, MEMBER_SECONDS
    to locate and read them. unread counts the members it left unread: git gave no answer, or the
    time ran out, before one was found or its files listed (said in the text with the files cut)."""

    def __init__(self):
        now = time.monotonic()
        self.end = now + MEMBER_SECONDS
        self.find_end = min(now + FIND_SECONDS, self.end)
        self.unread = 0

    def left(self, finding=False):
        return (self.find_end if finding else self.end) - time.monotonic()


class Budget(object):
    """The members' read budget: MEMBER_FILES files and MEMBER_BYTES bytes in all, each member in its
    turn held to its share (share()), and nothing once the members' time is spent; what it refuses is
    counted in cut."""

    def __init__(self, clock):
        self.files, self.bytes, self.cut = 0, 0, 0
        self.cap_files, self.cap_bytes = MEMBER_FILES, MEMBER_BYTES
        self.clock = clock

    def share(self, members_left):
        """Before a member is read: it may take an equal share of what is left among the members still
        to be read (it among them); what it leaves unused goes on to the next."""
        k = max(1, members_left)
        self.cap_files = self.files + (MEMBER_FILES - self.files) // k
        self.cap_bytes = self.bytes + (MEMBER_BYTES - self.bytes) // k

    def take(self, nbytes):
        """True, and counted, when a file of nbytes may be read; False, and counted as cut, if not."""
        if self.files >= self.cap_files or self.bytes + nbytes > self.cap_bytes:
            self.cut += 1
            return False
        if self.clock.left() <= 0:
            self.cut += 1                   # the members' time is spent
            return False
        self.files += 1
        self.bytes += nbytes
        return True


def gather(root, shown, q, docs, copies, budget=None, mapped=None):
    """Add the documents of the repository at root to docs, each (the path shown: shown + its path
    there; the request words it holds; those in its path; its kind; whether the distribution
    delivers it; whether it is a member's). This repository's files are read with no budget and git's
    failure is CannotRun; a member's under the budget and the members' time, its delivered files not
    at all, and a member git cannot list, or not in time, is said on stderr, counted in the clock's
    unread and adds nothing. Returns how many of the member's files were read."""
    member = budget is not None
    if not member:
        raw = git(root, "-c", "core.quotepath=off", "ls-files", "-z")
    else:
        rc, raw = member_git(root, "-c", "core.quotepath=off", "ls-files", "-z", left=budget.clock.left())
        if rc != 0:
            budget.clock.unread += 1
            write(sys.stderr, "%s: member %s not read: %s\n"
                  % (PROG, root, "git gave no answer in time" if rc < 0 else "git ls-files failed"))
            return 0
    tracked = {p.decode("utf-8", "surrogateescape") for p in raw.split(b"\0") if p}
    delivered = distributed(root)           # the engine's files, delivered there: tools, never parts
    before = budget.files if member else 0
    for path in sorted(tracked):
        if skipped(path) or adapter_twin(path, tracked):
            continue
        if member and path in delivered:
            continue                        # the engine's copy in a member: the session runs its own
        read = read_document(root, path, budget)
        if read is CUT:
            continue                        # the members' budget or time is spent: counted, not read
        if read is None or read[1] in copies:
            continue                        # no document, or a copy of one read before it
        text = read[0]
        copies.add(read[1])
        pw = (path_words(path) | (mapped or {}).get(path, set())) & q   # the map's words count as the path's
        held = (set(words(text)) & q) | pw
        docs.append((shown + path, held, pw, kind_of(path), path in delivered, member))
    return budget.files - before if member else 0


def corpus(top, q, members=(), clock=None, mapped=None):
    """The documents of this repository and of every found member, read once for the request words q:
    (docs, N, df, how many of the members' files the budget or the time cut). Each found member's
    "files" is set to how many of its were read. mapped: this repository's map (load_map)."""
    docs = []
    copies = set()
    gather(top, "", q, docs, copies, mapped=mapped)
    budget = Budget(clock or Clock())
    found = [m for m in members if m["found"]]
    for i, m in enumerate(found):
        budget.share(len(found) - i)
        m["files"] = gather(m["checkout"], shown_prefix(top, m["checkout"]), q, docs, copies, budget)
    df = {}
    for _, held, _, _, _, _ in docs:
        for w in held:
            df[w] = df.get(w, 0) + 1
    return docs, len(docs), df, budget.cut


def overlap(top, request, tools, files, members=(), clock=None, mapped=None):
    """Word overlap over the tracked files of this repository and of every found member: (the best
    `tools` commands and skills, the best `files` other documents, best first, each {"path",
    "words", "score", "kind"}; df of the request's words; N, the number of documents; how many of the
    members' files the budget or the time cut). Each found member's "files" is set to how many of its
    were read."""
    q = set(words(request))
    if not q:
        return [], [], {}, 0, 0
    docs, n, df, cut = corpus(top, q, members, clock, mapped)
    t, f = rank(docs, q, n, df, tools, files)
    return t, f, df, n, cut


def rank(docs, q, n, df, tools, files):
    """(the best `tools` commands and skills, the best `files` other documents) for the request words
    q, over docs read for q or for a set holding it."""
    idf = {w: math.log(n / c) for w, c in df.items()}
    ranked = []
    for path, held, pw, kind, delivered, member in docs:
        held = held & q
        parts = sorted(((idf[w] * (2 if w in pw else 1), w) for w in held if idf[w] > 0),
                       key=lambda t: (-t[0], t[1]))
        score = sum(c for c, _ in parts)
        if score > 0:
            ranked.append((score, path, [w for _, w in parts], kind, delivered, member))
    ranked.sort(key=lambda t: (-t[0], t[5], t[1]))   # a tie: the session repository first

    def part(r):
        return {"path": r[1], "words": r[2], "score": round(r[0], 4), "kind": r[3]}
    return ([part(r) for r in ranked if r[3] == "tool"][:tools],
            [part(r) for r in ranked if r[3] == "file" and not r[4]][:files])


# --- the project's map, the asks of a mixed request (phase 263) -------------------------------------
def load_map(top, tracked=None):
    """(path -> the map's words for it, the entries read, the paths it names that git does not track,
    a note when the map cannot be read). The map is .claude/router-map.json at the project's top:
    {"version": 1, "entries": [{"words": "<capability words>", "parts": ["<tracked path>", ...],
    "added": "<YYYY-MM-DD>", "task": "<id>"}]}. Only this repository's; a member's is never read."""
    full = os.path.join(top, MAP_REL)
    if not os.path.isfile(full):
        return {}, [], [], None
    try:
        with open(full, encoding="utf-8") as fh:
            data = json.load(fh)
        entries = data.get("entries") if isinstance(data, dict) else None
        if not isinstance(entries, list):
            raise ValueError("no entries list")
    except (OSError, ValueError) as exc:
        return {}, [], [], "the project's map %s was not read (%s)" % (MAP_REL, cut(" ".join(str(exc).split()), 80))
    if tracked is None:
        tracked = {x for x in git(top, "-c", "core.quotepath=off", "ls-files", "-z")
                   .decode("utf-8", "surrogateescape").split("\0") if x}
    mapped, kept, stale = {}, [], []
    for e in entries[:MAP_MAX]:
        if not isinstance(e, dict) or not isinstance(e.get("words"), str) or not isinstance(e.get("parts"), list):
            continue
        w = set(words(e["words"]))
        if not w:
            continue
        kept.append(e)
        for part in e["parts"]:
            if not isinstance(part, str):
                continue
            if part not in tracked:
                stale.append(part)
                continue
            mapped.setdefault(part, set()).update(w)
    return mapped, kept, sorted(set(stale)), None


def map_hits(request, entries, have=()):
    """Parts the map's entries reach for the request, after the project's own router answered: an entry
    counts when the request holds two of its words (all of them when it has fewer), its parts in its
    order, each once and none already listed."""
    q = set(words(request))
    out, seen = [], set(have)
    for e in entries:
        w = set(words(e["words"]))
        held = sorted(w & q)
        if len(held) < min(MIN_WORDS, len(w)):
            continue
        for part in e["parts"]:
            if isinstance(part, str) and part not in seen:
                seen.add(part)
                out.append({"path": part, "words": held, "score": 0, "kind": kind_of(part)})
    return out


def asks_of(request):
    """The asks of a mixed request: its list items (- * or 1. 1)) holding ASK_MIN_WORDS distinct words or
    more, when there are two or more of them; else []."""
    items = []
    for line in request.splitlines():
        m = ASK_RE.match(line)
        if m and len(set(words(m.group(1)))) >= ASK_MIN_WORDS:
            items.append(" ".join(m.group(1).split()))
    return items[:ASKS_MAX] if len(items) >= 2 else []


# --- members (PROJECT_CHARTER.md § 14) --------------------------------------------------------------
def norm(origin):
    """An origin as the estate compares it (scripts/lib/estate-reach.sh norm(), refs_check.py's
    norm()): the scp form or a URL; host lower-cased, a trailing '.' and a default port dropped; path
    stripped of its '/' and a trailing .git, lower-cased. "" when it is no URL (a local path)."""
    s = (origin or "").strip()
    if not s:
        return ""
    m = SCP.match(s)
    if m and "://" not in s:
        return host_path(m.group(1), m.group(2))
    try:
        u = urlsplit(s if "://" in s else "https://" + s)
        host = u.hostname or ""
        port = u.port
    except ValueError:
        return ""
    if port and not ((u.scheme == "https" and port == 443) or (u.scheme == "ssh" and port == 22)):
        host = "%s:%d" % (host, port)
    return host_path(host, u.path)


def host_path(host, path):
    h = host.lower().rstrip(".") if host else ""
    p = re.sub(r"\.git$", "", path.strip("/"), flags=re.I).lower() if path else ""
    return "%s/%s" % (h, p) if h and p else ""


def same_origin(url, declared):
    """True when a checkout's remote url is the declared origin: equal once normalised, or, when
    neither is a URL, equal as written."""
    a, b = norm(url), norm(declared)
    if a or b:
        return a == b
    return bool(url.strip()) and url.strip() == declared.strip()


def member_git(root, *args, left=None):
    """(exit, stdout) of git in root, running none of the programs its configuration names
    (MEMBER_GIT), inheriting no GIT_DIR or the like, and never looking for a repository above root
    (GIT_CEILING_DIRECTORIES: an empty or broken .git there would have git read the repository around
    it); given MEMBER_GIT_TIMEOUT, or `left` seconds when fewer. (-1, b"") when git cannot run, gives
    no answer in that time, or no time is left."""
    timeout = MEMBER_GIT_TIMEOUT if left is None else min(MEMBER_GIT_TIMEOUT, left)
    if timeout <= 0:
        return -1, b""
    env = {k: v for k, v in os.environ.items() if k not in GIT_PLACE}
    env["GIT_CEILING_DIRECTORIES"] = os.path.dirname(os.path.abspath(root))
    try:
        r = subprocess.run(["git", "-C", root] + list(MEMBER_GIT) + list(args), capture_output=True,
                           stdin=subprocess.DEVNULL, env=env, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return -1, b""
    return r.returncode, r.stdout


def member_path(value):
    """A member's path as § 14 allows it (relative, inside this repository, no '..' segment), with
    empty and '.' segments dropped, or "" for none."""
    if not isinstance(value, str):
        return ""
    p = value.strip()
    if not p or p.startswith("/") or any(c in p for c in "\0\n\r\t\\"):
        return ""
    segs = [s for s in p.split("/") if s not in ("", ".")]
    return "" if not segs or ".." in segs else "/".join(segs)


def origin_name(origin):
    """The folder a member's checkout is looked for under: its origin's last path segment without
    .git, the letters as written; "" when that is no folder name."""
    s = origin.strip().rstrip("/")
    seg = re.split(r"[/:]", s)[-1] if s else ""
    seg = re.sub(r"\.git$", "", seg, flags=re.I)
    return "" if seg in ("", ".", "..") or "\0" in seg or "\\" in seg else seg


def declared_members(top):
    """The members the relations block of this repository's progress.json (its working tree)
    declares, each {"origin", "path", "relation", "name"}, in its order: version 1, at most
    MEMBERS_MAX, each with a relation word and an origin or a usable path. [] for no such block."""
    try:
        with open(os.path.join(top, "progress.json"), "rb") as fh:
            data = fh.read(RECORD_MAX + 1)
    except OSError:
        return []
    if len(data) > RECORD_MAX or b'"relations"' not in data:
        return []                           # too large, or no block: most records are not parsed
    try:
        doc = json.loads(data.decode("utf-8-sig"))
    except (ValueError, UnicodeDecodeError, RecursionError):
        return []
    rel = doc.get("relations") if isinstance(doc, dict) else None
    if not isinstance(rel, dict) or rel.get("version") != 1 or not isinstance(rel.get("members"), list):
        return []
    out = []
    for m in rel["members"][:MEMBERS_MAX]:
        if not isinstance(m, dict) or not isinstance(m.get("relation"), str) or not m["relation"].strip():
            continue
        origin = m["origin"].strip() if isinstance(m.get("origin"), str) else ""
        path = member_path(m.get("path"))
        if not origin and not path:
            continue
        name = origin_name(origin) if origin else path.rsplit("/", 1)[-1]
        out.append({"origin": origin, "path": path, "relation": m["relation"], "name": name})
    return out


def inside(path, top):
    return path == top or path.startswith(top.rstrip("/") + "/")


def member_config(real, left):
    """{key: value} of remote.origin.url and core.hookspath as git reads them in the member at real,
    from every scope but the command line (where router.py points hooks at /dev/null), the last one
    read winning as with git config --get; None when git gave no answer in time."""
    rc, out = member_git(real, "config", "--show-scope", "--get-regexp",
                         r"^(remote\.origin\.url|core\.hookspath)$", left=left)
    if rc < 0:
        return None
    values = {}
    for line in out.decode("utf-8", "surrogateescape").splitlines() if rc == 0 else ():
        scope, _, rest = line.partition("\t")
        key, _, value = rest.partition(" ")
        if scope != "command" and key:
            values[key.lower()] = value.strip()
    return values


def locate(bases, m, taken, clock):
    """(the real path of member m's checkout on this host, its configuration, False), or (None, None,
    whether git gave no answer, or the members' time ran out, before it could be told). Looked for at
    its path under each base (this repository's top, then the main worktree's when this is a linked
    worktree) and in the folder named after its origin beside it, then in the home folder; the folder
    name as written, then in lower case. A folder counts only when it holds .git, is its repository's
    top, and its remote origin is the declared origin; a member that declares no origin counts at its
    path alone, and only inside the repository whose path it is."""
    names = [n for n in dict.fromkeys([m["name"], m["name"].lower()]) if n]
    places = []
    for base in bases:
        if m["path"]:
            places.append((os.path.join(base, m["path"]), base))
        if m["origin"]:
            places += [(os.path.join(os.path.dirname(base), name), None) for name in names]
    home = os.path.expanduser("~")
    if m["origin"] and os.path.isabs(home):
        places += [(os.path.join(home, name), None) for name in names]
    tried, late = set(), False
    for place, base in places:
        real = os.path.realpath(place)
        if real in tried or real in taken or not os.path.lexists(os.path.join(real, ".git")):
            continue
        tried.add(real)
        if not m["origin"] and not inside(real, base):
            continue                        # its path leads out of the repository it is declared in
        rc, out = member_git(real, "rev-parse", "--show-toplevel", left=clock.left(finding=True))
        if rc < 0:
            late = True
            continue
        if rc != 0 or os.path.realpath(out.decode("utf-8", "surrogateescape").strip()) != real:
            continue                        # its .git is no repository, or its work tree is elsewhere
        config = member_config(real, clock.left(finding=True))
        if config is None:
            late = True
            continue
        if not m["origin"] or same_origin(config.get("remote.origin.url", ""), m["origin"]):
            return real, config, False
    return None, None, late


def armed(checkout, config):
    """has_guard: the member's commit guard runs at its commits. Its .claude/hooks/pre-commit is an
    executable file and its own core.hooksPath (config, as member_config read it) is .claude/hooks,
    as /start-session Step 0.5 sets it, or that folder's absolute path. The setting is the
    repository's own and does not travel with a clone, and /start-session arms only its top and the
    folders right under it, so a guard that is there is often not armed."""
    hooks = os.path.join(checkout, ".claude", "hooks")
    hook = os.path.join(hooks, "pre-commit")
    if not (os.path.isfile(hook) and os.access(hook, os.X_OK)):
        return False
    value = (config or {}).get("core.hookspath", "")
    if not value:
        return False
    return os.path.realpath(os.path.join(checkout, os.path.expanduser(value))) == os.path.realpath(hooks)


def find_members(top, clock=None):
    """M1: every member the relations block declares, but one naming this repository and a repeat,
    located on this host within the members' time: [{"name", "origin", "relation", "checkout",
    "found", "nested", "has_guard"}], in the block's order. A member found nowhere is listed with
    checkout null; one git gave no answer for in time is too, said on stderr and counted in the
    clock's unread."""
    declared = declared_members(top)
    if not declared:
        return []
    clock = clock or Clock()
    real_top = os.path.realpath(top)
    bases = [real_top]
    rc, out = member_git(real_top, "rev-parse", "--git-common-dir", left=clock.left(finding=True))
    common = out.decode("utf-8", "surrogateescape").strip() if rc == 0 else ""
    if common:
        common = os.path.realpath(os.path.join(real_top, common))
        if os.path.basename(common) == ".git" and os.path.dirname(common) != real_top:
            bases.append(os.path.dirname(common))   # a linked worktree: the top of the main one
    rc, out = member_git(real_top, "config", "--get", "remote.origin.url", left=clock.left(finding=True))
    own = out.decode("utf-8", "replace").strip() if rc == 0 else ""
    seen, taken, listed = set(), set(bases), []
    for m in declared:
        key = norm(m["origin"]) or m["origin"] or "path:" + m["path"]
        if key in seen:
            continue                        # a repeat: the first stands
        seen.add(key)
        if m["origin"] and own and same_origin(own, m["origin"]):
            continue                        # it names this repository itself
        checkout, config, late = locate(bases, m, taken, clock)
        if checkout:
            taken.add(checkout)
        elif late:
            clock.unread += 1
            write(sys.stderr, "%s: member %s not looked for: git gave no answer within the members' time\n"
                  % (PROG, m["name"] or m["path"]))
        listed.append({"name": m["name"], "origin": m["origin"] or None, "relation": m["relation"],
                       "checkout": checkout, "found": checkout is not None,
                       "nested": bool(checkout) and inside(checkout, real_top),
                       "has_guard": bool(checkout) and armed(checkout, config)})
    return listed


def shown_prefix(top, checkout):
    """How a member's files are shown from this repository's top: "<path>/" inside it, "../<folder>/"
    beside it, else the checkout's absolute path and "/"."""
    real_top = os.path.realpath(top)
    if inside(checkout, real_top):
        return os.path.relpath(checkout, real_top) + "/"
    if os.path.dirname(checkout) == os.path.dirname(real_top):
        return "../" + os.path.basename(checkout) + "/"
    return checkout.rstrip("/") + "/"


def distributed(top):
    """The paths .claude/distribution-manifest.json lists: what the estate's distribution delivers
    and overwrites (the commit guard, the skills' scripts). They are not the project's own parts to
    build on, so they never take a file slot; a delivered skill or command still ranks as a tool.
    /distribute-defaults writes "files" as an object, path -> {sha256, source}; a list of paths is
    read too."""
    try:
        with open(os.path.join(top, ".claude", "distribution-manifest.json"), encoding="utf-8") as fh:
            listed = json.load(fh).get("files")
    except (OSError, ValueError, AttributeError):
        return set()
    if isinstance(listed, dict):
        listed = list(listed)               # the form the distribution writes: its keys are the paths
    if not isinstance(listed, list):
        return set()
    return {f for f in listed if isinstance(f, str)} | {".claude/distribution-manifest.json"}


def death_signal():
    """A preexec_fn that has the kernel kill the project router when router.py dies (Linux's
    PR_SET_PDEATHSIG, by any signal, SIGKILL too), or None where that cannot be had."""
    try:
        import ctypes
        prctl = ctypes.CDLL(None, use_errno=True).prctl
    except (ImportError, OSError, AttributeError):
        return None
    parent = os.getpid()

    def arm():
        prctl(1, signal.SIGKILL, 0, 0, 0)   # 1 is PR_SET_PDEATHSIG
        if os.getppid() != parent:          # router.py died before the request was armed
            os.kill(os.getpid(), signal.SIGKILL)
    return arm


def run_project_router(top, request, timeout):
    """(declared, parts, why it failed). declared is ROUTER_REL when the file exists, else None."""
    full = os.path.join(top, ROUTER_REL)
    try:
        st = os.lstat(full)
    except FileNotFoundError:
        return None, None, None
    except OSError as exc:
        return ROUTER_REL, None, "it cannot be read (%s)" % (exc.strerror or exc)
    if not stat.S_ISREG(st.st_mode):
        return ROUTER_REL, None, "it is not a regular file"
    if not os.access(full, os.X_OK):
        return ROUTER_REL, None, "it is not executable"
    data = request if request.endswith("\n") else request + "\n"
    started = []                            # the router, once started, for the signal handlers

    def on_signal(signum, frame):           # router.py is being ended: take the router with it
        for proc in started:
            kill_now(proc)
        os._exit(128 + signum)
    old = {}
    for sig in DEATH_SIGNALS:
        try:
            old[sig] = signal.signal(sig, on_signal)
        except (ValueError, OSError):       # not the main thread: the kernel's death signal only
            pass
    try:
        try:
            proc = subprocess.Popen([full], cwd=top, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, start_new_session=True,
                                    preexec_fn=death_signal())
        except (OSError, subprocess.SubprocessError) as exc:
            return ROUTER_REL, None, "it did not start (%s)" % (getattr(exc, "strerror", None) or exc)
        started.append(proc)
        try:
            out, err = proc.communicate(data.encode("utf-8", "surrogateescape"), timeout=timeout)
        except subprocess.TimeoutExpired:
            exited = proc.poll() is not None
            kill_group(proc)
            if exited:
                return ROUTER_REL, None, "it left a process holding its output"
            return ROUTER_REL, None, "it gave no answer within %g s" % timeout
    finally:
        for sig, handler in old.items():
            try:
                signal.signal(sig, handler)
            except (ValueError, OSError, TypeError):
                pass
    if proc.returncode != 0:
        if proc.returncode < 0:
            why = "it was ended by signal %d" % -proc.returncode
        else:
            why = "it exited %d" % proc.returncode
        last = [l.strip() for l in err.decode("utf-8", "replace").splitlines() if l.strip()]
        if last:                            # its own words stay out of the text: they can hold the request
            write(sys.stderr, "%s: %s: %s\n" % (PROG, ROUTER_REL, cut(last[-1], STDERR_CAP)))
        return ROUTER_REL, None, why
    lines = [l.rstrip() for l in out.decode("utf-8", "replace").splitlines() if l.strip()]
    if not lines:
        return ROUTER_REL, None, "it printed nothing"
    parts = []
    for l in lines[:ROUTER_LINES]:
        line = l[:ROUTER_LINE_CAP]
        first = line.split()[0].rstrip(":,;") if line.split() else ""
        parts.append({"path": line, "words": [], "score": 0, "kind": kind_of(first)})
    return ROUTER_REL, parts, None


def kill_now(proc):
    """Kill the project router's process group at once, nothing waited for (a signal handler's part)."""
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except OSError:
        try:
            proc.kill()
        except OSError:
            pass


def kill_group(proc):
    """End the project router and everything it started, and reap it."""
    kill_now(proc)
    try:
        proc.communicate(timeout=2)
    except (subprocess.TimeoutExpired, OSError, ValueError):
        pass
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        pass


def decisions(top, request, df=None, n=0):
    """The governing decisions a request may touch: [{"id", "home"}], in the declaration's order.
    With word overlap's df and N, a word held by more than DECISION_DF_MAX of the documents counts not."""
    q = {w for w in words(request) if len(w) >= DECISION_WORD_MIN}
    if n:
        q = {w for w in q if (df or {}).get(w, 0) / n <= DECISION_DF_MAX}
    if not q:
        return []
    path = os.path.join(top, ".claude", "governing-decisions.json")
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as exc:
        write(sys.stderr, "%s: .claude/governing-decisions.json not read: %s\n"
              % (PROG, " ".join(str(exc).split())))
        return []
    listed = data.get("decisions") if isinstance(data, dict) else None
    if not isinstance(listed, list):
        return []
    entries = [d for d in listed if isinstance(d, dict) and isinstance(d.get("id"), str)]
    superseded = {d.get("supersedes") for d in entries if isinstance(d.get("supersedes"), str)}
    out = []
    for d in entries:
        if d["id"] in superseded:
            continue
        homes = [h for h in d.get("homes") or [] if isinstance(h, dict)] if isinstance(d.get("homes"), list) else []
        text = d["id"] + " " + " ".join(h["heading"] for h in homes if isinstance(h.get("heading"), str))
        if not q & set(words(text)):
            continue
        home = ""
        if homes:
            first = homes[0]
            home = first.get("path") if isinstance(first.get("path"), str) else ""
            if isinstance(first.get("heading"), str) and first["heading"]:
                home = (home + " § " + first["heading"]).strip()
        out.append({"id": d["id"], "home": home or "(no home declared)"})
    return out


def shape(request):
    """{"process": [words], "share": n} when the request reads as process (SHAPE), else None."""
    q = sorted(set(words(request)))
    if not q:
        return None
    proc = [w for w in q if w in PROCESS or w.isdigit()]
    share = len(proc) / len(q)
    if len(proc) >= PROCESS_MIN and share >= PROCESS_SHARE:
        return {"process": proc, "share": round(share, 2)}
    return None


def git_common_dir(top):
    try:
        p = subprocess.run(["git", "-C", top, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    d = p.stdout.decode("utf-8", "surrogateescape").strip()
    return d if p.returncode == 0 and d and os.path.isdir(d) else None


def record(top, request, res):
    """RECORD: add this answer to the git common dir's record; a failure is said on stderr only."""
    if not res["parts"] and not res["near"]:
        return
    d = git_common_dir(top)
    if not d:
        write(sys.stderr, "%s: no record kept: the git directory was not found\n" % PROG)
        return
    path = os.path.join(d, RECORD_NAME)
    try:
        with open(path, encoding="utf-8") as fh:
            old = json.load(fh)
        old = old.get("answers") if isinstance(old, dict) else None
    except (OSError, ValueError):
        old = None
    now = time.time()
    entry = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)), "epoch": int(now),
             "goal": " ".join(request.split())[:RECORD_GOAL], "source": res["source"],
             "parts": [p["path"] for p in res["parts"]], "near": [p["path"] for p in res["near"]]}
    answers = ([a for a in old if isinstance(a, dict)] if isinstance(old, list) else []) + [entry]
    tmp = path + ".%d.tmp" % os.getpid()
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump({"tool": PROG, "answers": answers[-RECORD_KEEP:]}, fh, ensure_ascii=False)
        os.replace(tmp, path)
    except OSError as exc:
        write(sys.stderr, "%s: no record kept: %s\n" % (PROG, exc.strerror or exc))
        try:
            os.unlink(tmp)
        except OSError:
            pass


def cut(text, cap):
    return text if len(text) <= cap else text[:cap - 3].rstrip() + "..."


def plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def of_member(path, members):
    """True for a part that is a member's file: shown as "../<folder>/<file>" or by its absolute
    path, or under a found nested member's "<path>/"."""
    if path.startswith(("../", "/")):
        return True
    return any(m["found"] and m["nested"] and path.startswith(m["shown"]) for m in members)


def compose(label, note, parts, decided, unread=0, unread_members=0, tail=TAIL, near=(), asks=None):
    """The block a session sees: at most TEXT_CAP characters, the first line HEAD exactly, the tools
    list before the files list, then what the members' budget and time left unread; past the cap the
    last files, then the last tools, are withheld."""
    head = [HEAD % label] + ([note] if note else [])
    items = []
    for p in list(parts) + list(near):
        shown = ", ".join(p["words"][:LINE_WORDS])
        items.append(("near" if near and p in near else p["kind"],
                      cut("- %s (%s)" % (p["path"], shown) if shown else "- %s" % p["path"], 240)))
    dec = []
    if decided:
        dec = [cut("decisions it may touch: " + "; ".join("%s -> %s" % (d["id"], d["home"]) for d in decided),
                   DECISIONS_CAP)]
    what = ([plural(unread, "file")] if unread else []) + ([plural(unread_members, "member")] if unread_members else [])
    more = ["(members: %s not read)" % " and ".join(what)] if what else []
    if asks:                                # a mixed request: each ask under its own line
        items = []
        for i, (ask, mine) in enumerate(asks, 1):
            items.append(("ask", cut(ASK_HEAD % (i, ask), 160)))
            for p in mine:
                shown = ", ".join(p["words"][:LINE_WORDS])
                items.append(("part", cut("- %s (%s)" % (p["path"], shown), 240)))
            if not mine:
                items.append(("part", ASK_NONE))
    keep = len(items)
    while True:
        body = []
        if asks:
            body = [l for _, l in items[:keep]] + (["- (%d more not shown)" % sum(1 for k, _ in items[keep:] if k == "part")]
                                                   if keep < len(items) else [])
        for kind, title in (() if asks else (("tool", TOOLS_HEAD), ("file", FILES_HEAD), ("near", NEAR_HEAD))):
            mine = [l for k, l in items[:keep] if k == kind]
            gone = sum(1 for k, _ in items[keep:] if k == kind)
            if mine or gone:
                body += [title] + mine + (["- (%d more not shown)" % gone] if gone else [])
        text = "\n".join(head + body + more + dec + [tail])
        if len(text) <= TEXT_CAP or keep == 0:
            return text[:TEXT_CAP]
        keep -= 1


def route(args, cwd):
    top = project_top(cwd)
    request = args.request
    res = {"tool": PROG, "exit": 0, "source": "none", "router": None, "parts": [], "near": [],
           "shape": None, "asks": [], "unfound": [], "map": {"entries": 0, "stale": []},
           "decisions": [], "members": [], "text": ""}
    if not request.strip():
        return res
    mapped, entries, stale, map_note = load_map(top)
    res["map"] = {"entries": len(entries), "stale": stale}
    clock = Clock()
    members = find_members(top, clock)
    for m in members:
        m["files"] = 0
    res["members"] = members
    declared, parts, why = run_project_router(top, request, args.timeout)
    res["router"] = declared
    note, df, n, unread, unread_members = None, None, 0, 0, 0
    asks = []
    if parts:
        res["source"], label = "project", LABEL_PROJECT
        parts = parts + map_hits(request, entries, [p["path"] for p in parts])   # the map after the router's lines
        parts = [p for p in parts if p["kind"] == "tool"] + [p for p in parts if p["kind"] == "file"]
    else:
        q = set(words(request))
        docs, n, df, unread = corpus(top, q, members, clock, mapped) if q else ([], 0, {}, 0)
        tools, files = rank(docs, q, n, df, args.tools, args.files) if q else ([], [])
        unread_members = clock.unread
        parts = tools + files
        if not any(len(p["words"]) >= MIN_WORDS for p in parts):
            if len(q) >= NEAR_REQUEST_WORDS:   # NEAR: below the bar, never empty
                ranked = sorted(parts, key=lambda p: -p["score"])[:NEAR]
                res["near"] = [p for p in ranked if p["kind"] == "tool"] + [p for p in ranked if p["kind"] == "file"]
                res["unfound"] = sorted(w for w in q if not df.get(w))
            parts = []                      # single shared words only: no answer
        for ask in asks_of(request):        # a mixed request: each ask ranked on its own words
            aq = set(words(ask))
            t, f = rank(docs, aq, n, df, ASK_PARTS, ASK_PARTS)
            mine = [p for p in t + f if len(p["words"]) >= MIN_WORDS]
            mine = sorted(mine, key=lambda p: (p["kind"] != "tool", -p["score"]))[:ASK_PARTS]
            asks.append((ask, mine))
            res["asks"].append({"text": ask, "parts": mine})
        if asks:
            seen, union = set(), []
            for _, mine in asks:
                for p in mine:
                    if p["path"] not in seen:
                        seen.add(p["path"])
                        union.append(p)
            parts = union
            res["near"], res["unfound"] = [], []
        label = LABEL_OVERLAP
        if parts:
            res["source"] = "overlap"
        if why:
            note = "the project's router failed: %s; word overlap instead" % cut(why, NOTE_CAP)
    res["parts"] = parts
    res["shape"] = shape(request)
    if res["shape"]:
        line = SHAPE_LINE % ", ".join(res["shape"]["process"][:8])
        note = line if not note else note + "\n" + line
    for line in ([map_note] if map_note else []) + ([MAP_STALE_LINE % (plural(len(stale), "path"), ", ".join(stale[:3]))]
                                                    if stale else []) + \
            ([NOFOUND_LINE % ", ".join(res["unfound"][:10])] if res["unfound"] else []):
        note = line if not note else note + "\n" + line
    res["decisions"] = decisions(top, request, df, n)
    if parts or res["near"] or res["shape"] or res["unfound"]:
        nested = [dict(m, shown=shown_prefix(top, m["checkout"])) for m in members if m["found"] and m["nested"]]
        tail = TAIL_MEMBER if any(of_member(p["path"], nested) for p in parts + res["near"]) else TAIL
        res["text"] = compose(label, note, parts, res["decisions"], unread, unread_members, tail, res["near"],
                              asks or None)
    elif note:
        write(sys.stderr, "%s: %s, which found nothing\n" % (PROG, note))
    if args.record:
        record(top, request, res)
    return res


def capability_words(goal):
    """The goal's words for a map entry: in its order, each once, no process word and no bare number."""
    out = []
    for w in words(goal):
        if w not in out and w not in PROCESS and not w.isdigit():
            out.append(w)
    return out


def reachable(args, cwd):
    """--reachable: (exit, result) for whether the router, asked the goal, lists each path; with
    --write-map an entry for those it does not is added to the project's map and the goal asked again."""
    top = project_top(cwd)
    tracked = {x for x in git(top, "-c", "core.quotepath=off", "ls-files", "-z")
               .decode("utf-8", "surrogateescape").split("\0") if x}
    asked = [p[2:] if p.startswith("./") else p for p in args.reachable]
    args.record = False
    # A byte-identical copy (the engine's _project-template/ mirrors) is never listed: the router keeps the
    # first copy in path order (read_document's copy key). Such a path is reached through that copy.
    keys = {}
    for t in sorted(tracked):
        r = read_document(top, t) if not skipped(t) else None
        if r and r is not CUT:
            keys.setdefault(r[1], t)
    via = {}
    for p in asked:
        r = read_document(top, p) if p in tracked else None
        k = keys.get(r[1]) if r and r is not CUT else None
        via[p] = k if k and k != p else p
    paths = list(dict.fromkeys(via[p] for p in asked))

    def ask():
        return {p["path"] for p in route(args, top)["parts"]}
    named = ask()
    out = {"tool": PROG, "exit": 0, "goal": " ".join(args.request.split())[:RECORD_GOAL], "paths": [],
           "map_written": None}
    missing = [p for p in paths if p in tracked and p not in named]
    if missing and args.write_map:
        cw = capability_words(args.request)
        if len(cw) >= MIN_WORDS:
            full = os.path.join(top, MAP_REL)
            try:
                with open(full, encoding="utf-8") as fh:
                    data = json.load(fh)
                if not isinstance(data, dict) or not isinstance(data.get("entries"), list):
                    raise ValueError("no entries list")
            except FileNotFoundError:
                data = {"version": 1, "entries": []}
            except (OSError, ValueError) as exc:
                raise CannotRun("the project's map %s cannot be read, so nothing was added: %s" % (MAP_REL, exc))
            entry = {"words": " ".join(cw), "parts": missing, "added": time.strftime("%Y-%m-%d", time.gmtime())}
            if args.task:
                entry["task"] = args.task
            data["entries"].append(entry)
            tmp = full + ".%d.tmp" % os.getpid()
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
                fh.write("\n")
            os.replace(tmp, full)
            out["map_written"] = entry
            named = ask()
    for a in asked:
        p = via[a]
        state = ("not tracked: git add it first" if p not in tracked else
                 "reached" if p in named else "NOT reached")
        if state == "NOT reached" and args.write_map:
            state = ("NOT reached: the goal holds fewer than %d capability words to map it by" % MIN_WORDS
                     if out["map_written"] is None else
                     "NOT reached even with the map entry: restate the goal with this part's own words")
        if p != a:
            state += " (through its copy %s, which the router lists)" % p
        out["paths"].append({"path": a, "state": state})
    out["exit"] = 0 if all(x["state"].startswith("reached") for x in out["paths"]) else 3
    lines = ["router reachable (%s): %d of %d reached" % (
        cut(out["goal"], 60), sum(1 for x in out["paths"] if x["state"].startswith("reached")), len(asked))]
    lines += ["- %s: %s" % (x["path"], x["state"]) for x in out["paths"]]
    if out["map_written"]:
        lines.append("map entry added to %s: words \"%s\" -> %s" % (
            MAP_REL, out["map_written"]["words"], ", ".join(out["map_written"]["parts"])))
    out["text"] = "\n".join(lines)
    return out["exit"], out


def ledger(top, days):
    """--ledger: what the record says of the router's use over the last `days` days."""
    d = git_common_dir(top)
    answers = []
    try:
        with open(os.path.join(d or "", RECORD_NAME), encoding="utf-8") as fh:
            answers = json.load(fh).get("answers") or []
    except (OSError, ValueError, AttributeError):
        answers = []
    since = time.time() - days * 86400
    recent = [a for a in answers if isinstance(a, dict) and isinstance(a.get("epoch"), (int, float))
              and a["epoch"] >= since]
    commits = [c for a in recent for c in (a.get("commits") or []) if isinstance(c, dict)]
    built = sum(1 for c in commits if c.get("built_on"))
    res = {"tool": PROG, "exit": 0, "days": days, "answers": len(recent),
           "covered": sum(1 for a in recent if a.get("parts")),
           "near_only": sum(1 for a in recent if not a.get("parts") and a.get("near")),
           "with_commits": sum(1 for a in recent if a.get("commits")),
           "commits": len(commits), "built_on": built, "beside": len(commits) - built}
    res["text"] = ("router ledger (last %d days): %d answers kept (%d covered, %d near misses only); %d commits "
                   "after them: %d built on what was named, %d beside it" % (
                       days, res["answers"], res["covered"], res["near_only"], res["commits"], built,
                       res["beside"]))
    return res


def write(stream, text):
    """Write and flush; a reader that went away is no error, and the flush at exit cannot fail on it."""
    if stream is None:
        return
    try:
        stream.write(text)
        stream.flush()
    except BrokenPipeError:
        try:
            fd = os.open(os.devnull, os.O_WRONLY)
            os.dup2(fd, stream.fileno())
            os.close(fd)
        except (OSError, ValueError):
            pass
    except OSError:
        pass


def read_request(args):
    if args.goal is not None:
        return args.goal
    try:
        if args.goal_file == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(args.goal_file, "rb") as fh:
                data = fh.read()
    except OSError as exc:
        raise CannotRun("cannot read the request from %s: %s" % (args.goal_file, exc.strerror or exc))
    return data.decode("utf-8", "replace")


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="router.py",
        description="Before the work: the parts of this project a request should build on. Advisory.")
    goal = ap.add_mutually_exclusive_group(required=True)
    goal.add_argument("--goal", metavar="TEXT", help="the request, in plain words")
    goal.add_argument("--goal-file", metavar="FILE", help="read the request from FILE ('-' is stdin)")
    goal.add_argument("--members", action="store_true",
                      help="print where this repository's members are on this host, as one JSON object")
    goal.add_argument("--ledger", action="store_true",
                      help="summarise the record: answers kept and whether the commits after them built on them")
    ap.add_argument("--days", type=int, default=14, help="the ledger's window in days (default 14)")
    ap.add_argument("--reachable", nargs="+", metavar="PATH",
                    help="say whether the router, asked the goal, lists each of these tracked paths (exit 3 if not)")
    ap.add_argument("--write-map", action="store_true",
                    help="with --reachable: add a map entry for each path not reached, then ask again")
    ap.add_argument("--task", metavar="ID", help="with --write-map: the task id kept in the entry")
    ap.add_argument("-C", metavar="DIR", default=".", dest="cwd", help="run in DIR")
    ap.add_argument("--json", action="store_true", help="one JSON object on stdout")
    ap.add_argument("--tools", type=int, default=TOOLS,
                    help="how many skills and commands word overlap lists (default 3)")
    ap.add_argument("--files", type=int, default=FILES, help="how many other files word overlap lists (default 5)")
    ap.add_argument("--record", action="store_true",
                    help="keep what the answer named in the git directory, for the commit guard")
    ap.add_argument("--timeout", type=float, default=TIMEOUT,
                    help="seconds the project's own router may take (default 15)")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    if args.tools < 0 or args.files < 0 or args.tools + args.files < 1:
        ap.error("--tools and --files must be 0 or more, and not both 0")
    if not (args.timeout > 0 and math.isfinite(args.timeout)):
        ap.error("--timeout must be a number of seconds above 0")
    try:
        if args.members:
            res = {"tool": PROG, "exit": 0, "members": find_members(project_top(os.path.abspath(args.cwd)))}
            write(sys.stdout, json.dumps(res, ensure_ascii=False) + "\n")
            return 0
        if args.ledger:
            res = ledger(project_top(os.path.abspath(args.cwd)), max(1, args.days))
            write(sys.stdout, (json.dumps(res, ensure_ascii=False) if args.json else res["text"]) + "\n")
            return 0
        if args.write_map and not args.reachable:
            ap.error("--write-map goes with --reachable")
        args.request = read_request(args)
        if args.reachable:
            rc, res = reachable(args, os.path.abspath(args.cwd))
            write(sys.stdout, (json.dumps(res, ensure_ascii=False) if args.json else res["text"]) + "\n")
            return rc
        args.record = args.record or os.environ.get("SYNDICATE_ROUTER_RECORD", "") == "1"
        res = route(args, os.path.abspath(args.cwd))
    except CannotRun as exc:
        why = " ".join(str(exc).split())
        if args.members:
            write(sys.stdout, json.dumps({"tool": PROG, "exit": 2, "error": why, "members": []}) + "\n")
        elif args.json:
            write(sys.stdout, json.dumps({"tool": PROG, "exit": 2, "error": why, "source": "none",
                                          "router": None, "parts": [], "near": [], "shape": None,
                                          "decisions": [], "members": [],
                                          "text": ""}) + "\n")
        write(sys.stderr, "%s: cannot run: %s\n" % (PROG, why))
        return 2
    if args.json:
        write(sys.stdout, json.dumps(res, ensure_ascii=False) + "\n")
    elif res["text"]:
        write(sys.stdout, res["text"] + "\n")
    return 0


def run(argv=None):
    """main(), with a defect anywhere as exit 2 in one line, never Python's exit 1."""
    try:
        return main(argv)
    except SystemExit:
        raise
    except Exception as exc:
        write(sys.stderr, "%s: cannot run: %s: %s\n" % (PROG, type(exc).__name__, " ".join(str(exc).split())))
        return 2


if __name__ == "__main__":
    sys.exit(run())
