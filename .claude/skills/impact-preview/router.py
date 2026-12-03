#!/usr/bin/env python3
"""router: before the work, the parts of this project a request should build on.

WHY THIS EXISTS. On 2026-12-03 cad-designer's sessions were measured on vsb-147: none of them asked
which existing parts a request should build on before designing, and the impact preview fired only
at a file's first edit, after the design was done (the engine's phase 253, from the operator's word
"of course you need to add and correct it with ALL PROJECTS"). This tool answers that question for
any project, from a request in plain words, so a hook can show the answer at every work request
without anyone remembering to ask. It is advisory: it never writes a file, and nothing depends on
its answer.

USAGE
  python3 -I router.py [-C DIR] [--json] [--tools N] [--files N] [--timeout S] (--goal TEXT | --goal-file FILE)
    --goal-file -   reads the request from stdin
    --tools N       how many skills and commands word overlap lists (default 3)
    --files N       how many other files word overlap lists (default 5)
    --timeout S     how long the project's own router may take, in seconds (default 15)

THE ANSWER is two lists: "tools that already do it:", the project's commands and skills
(.claude/commands/<name>.md and .claude/skills/<name>/SKILL.md, under any folder), and "files to
build on:", every other part. Tools come first, so a skill that already does the work is seen before
a script that merely holds the same words.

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
     working tree, leaving out symbolic links, a file over 512 KB, a binary file (a NUL in its first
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
     score, ties by path; a score of 0 is no match. The best --tools commands and skills and the best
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
  none. --json prints one object: tool, exit, source ("project", "overlap" or "none"), router
  (".claude/router" when the project has one, else null), parts (path, words, score, kind "tool" or
  "file"; tools first), decisions (id, home) and text.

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
import unicodedata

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
DECISION_WORD_MIN = 4        # a request word this long or longer can touch a decision
DECISION_DF_MAX = 0.1        # a word held by more than this share of the documents touches none
DECISIONS_CAP = 400          # characters of the decisions line
NOTE_CAP = 160               # characters of the reason a project router failed
STDERR_CAP = 200             # characters of the project router's last stderr line passed on
SKIP_SEGMENTS = {"_archive", "archive", "node_modules", "vendor"}
RECORDS = {"session_notes.md", "progress.json", "IMPLEMENTATION_PLAN.md", "consult_notes.md"}
HEAD = "router, request (%s; advisory): existing parts to build on"
LABEL_PROJECT = "the project's own router .claude/router"
LABEL_OVERLAP = "word overlap"
TOOLS_HEAD = "tools that already do it:"
FILES_HEAD = "files to build on:"
TAIL = "Before changing a file: python3 .claude/skills/impact-preview/impact_preview.py <path>"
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


def read_document(top, path):
    """(the text whose words count for this tracked path, what makes it a copy of another), or None
    when it is no document. Two documents are copies when they have the same file name, the same size
    and the same bytes read (a whole SKILL.md or command; an ordinary file's first 6000 bytes)."""
    full = os.path.join(top, path)
    try:
        st = os.lstat(full)
    except OSError:
        return None                         # deleted in the working tree, or unreadable
    if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_BYTES:
        return None                         # a symbolic link, a submodule, or too large
    whole = os.path.basename(path) == "SKILL.md" or COMMAND_RE.search(path)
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


def overlap(top, request, tools, files):
    """Word overlap over the tracked files: (the best `tools` commands and skills, the best `files`
    other documents, best first, each {"path", "words", "score", "kind"}; df of the request's words;
    N, the number of documents)."""
    q = set(words(request))
    if not q:
        return [], [], {}, 0
    raw = git(top, "-c", "core.quotepath=off", "ls-files", "-z")
    tracked = {p.decode("utf-8", "surrogateescape") for p in raw.split(b"\0") if p}
    docs = []                               # (path, request words it holds, those in its path)
    copies = set()
    for path in sorted(tracked):
        if skipped(path) or adapter_twin(path, tracked):
            continue
        read = read_document(top, path)
        if read is None or read[1] in copies:
            continue                        # no document, or a copy of one read before it
        text = read[0]
        copies.add(read[1])
        pw = path_words(path) & q
        held = (set(words(text)) & q) | pw
        docs.append((path, held, pw))
    n = len(docs)
    df = {}
    for _, held, _ in docs:
        for w in held:
            df[w] = df.get(w, 0) + 1
    idf = {w: math.log(n / c) for w, c in df.items()}
    ranked = []
    for path, held, pw in docs:
        parts = sorted(((idf[w] * (2 if w in pw else 1), w) for w in held if idf[w] > 0),
                       key=lambda t: (-t[0], t[1]))
        score = sum(c for c, _ in parts)
        if score > 0:
            ranked.append((score, path, [w for _, w in parts]))
    ranked.sort(key=lambda t: (-t[0], t[1]))

    def part(r):
        return {"path": r[1], "words": r[2], "score": round(r[0], 4), "kind": kind_of(r[1])}
    found = [part(r) for r in ranked]
    delivered = distributed(top)            # the engine's files, delivered here: tools, never parts
    return ([p for p in found if p["kind"] == "tool"][:tools],
            [p for p in found if p["kind"] == "file" and p["path"] not in delivered][:files], df, n)


def distributed(top):
    """The paths .claude/distribution-manifest.json lists: what the estate's distribution delivers
    and overwrites (the commit guard, the skills' scripts). They are not the project's own parts to
    build on, so they never take a file slot; a delivered skill or command still ranks as a tool."""
    try:
        with open(os.path.join(top, ".claude", "distribution-manifest.json"), encoding="utf-8") as fh:
            listed = json.load(fh).get("files")
    except (OSError, ValueError, AttributeError):
        return set()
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


def cut(text, cap):
    return text if len(text) <= cap else text[:cap - 3].rstrip() + "..."


def compose(label, note, parts, decided):
    """The block a session sees: at most TEXT_CAP characters, the first line HEAD exactly, the tools
    list before the files list; past the cap the last files, then the last tools, are withheld."""
    head = [HEAD % label] + ([note] if note else [])
    items = []
    for p in parts:
        shown = ", ".join(p["words"][:LINE_WORDS])
        items.append((p["kind"], cut("- %s (%s)" % (p["path"], shown) if shown else "- %s" % p["path"], 240)))
    dec = []
    if decided:
        dec = [cut("decisions it may touch: " + "; ".join("%s -> %s" % (d["id"], d["home"]) for d in decided),
                   DECISIONS_CAP)]
    keep = len(items)
    while True:
        body = []
        for kind, title in (("tool", TOOLS_HEAD), ("file", FILES_HEAD)):
            mine = [l for k, l in items[:keep] if k == kind]
            gone = sum(1 for k, _ in items[keep:] if k == kind)
            if mine or gone:
                body += [title] + mine + (["- (%d more not shown)" % gone] if gone else [])
        text = "\n".join(head + body + dec + [TAIL])
        if len(text) <= TEXT_CAP or keep == 0:
            return text[:TEXT_CAP]
        keep -= 1


def route(args, cwd):
    top = project_top(cwd)
    request = args.request
    res = {"tool": PROG, "exit": 0, "source": "none", "router": None, "parts": [], "decisions": [],
           "text": ""}
    if not request.strip():
        return res
    declared, parts, why = run_project_router(top, request, args.timeout)
    res["router"] = declared
    note, df, n = None, None, 0
    if parts:
        res["source"], label = "project", LABEL_PROJECT
        parts = [p for p in parts if p["kind"] == "tool"] + [p for p in parts if p["kind"] == "file"]
    else:
        tools, files, df, n = overlap(top, request, args.tools, args.files)
        parts = tools + files
        if not any(len(p["words"]) >= MIN_WORDS for p in parts):
            parts = []                      # single shared words only: no answer
        label = LABEL_OVERLAP
        if parts:
            res["source"] = "overlap"
        if why:
            note = "the project's router failed: %s; word overlap instead" % cut(why, NOTE_CAP)
    res["parts"] = parts
    res["decisions"] = decisions(top, request, df, n)
    if parts:
        res["text"] = compose(label, note, parts, res["decisions"])
    elif note:
        write(sys.stderr, "%s: %s, which found nothing\n" % (PROG, note))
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
    ap.add_argument("-C", metavar="DIR", default=".", dest="cwd", help="run in DIR")
    ap.add_argument("--json", action="store_true", help="one JSON object on stdout")
    ap.add_argument("--tools", type=int, default=TOOLS,
                    help="how many skills and commands word overlap lists (default 3)")
    ap.add_argument("--files", type=int, default=FILES, help="how many other files word overlap lists (default 5)")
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
        args.request = read_request(args)
        res = route(args, os.path.abspath(args.cwd))
    except CannotRun as exc:
        why = " ".join(str(exc).split())
        if args.json:
            write(sys.stdout, json.dumps({"tool": PROG, "exit": 2, "error": why, "source": "none",
                                          "router": None, "parts": [], "decisions": [], "text": ""}) + "\n")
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
