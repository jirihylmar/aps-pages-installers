#!/usr/bin/env python3
"""decision-guard: live text must not contradict the project's governing decisions.

WHY THIS EXISTS. A decision the operator made was agreed in one session and lost in a later one,
and the operator had to repeat it: about 55 of the operator's own prompts in at least 18 projects
between June and November 2026, at the same rate in November as in June. The operator, 2026-11-30:
"we agree now and loose this later. prevent this loss at all levels." A project names its governing
decisions in .claude/governing-decisions.json, each with one home per language, the wording it
replaced, and planted sentences that prove the refusal works. This checker refuses live text that
still carries the replaced wording, reports a home's sentences copied into other files, and lists
the decisions at session start with the mistake that broke each one.

WHAT IT REPORTS (exit 1)
  contradiction  a refused phrase in a live file (live globs minus exempt globs, the declaration
                 itself never), with file:line, the decision, the phrase, its homes and how to
                 supersede it
  copy           a sentence of 60 or more normalized characters from a home's section that also
                 appears in another live file outside that decision's homes: both paths, both lines
  pointer        a pointer file that names none of the decision's home headings, or is not there
  home           a home file that is not there, has no Markdown heading with the declared text, or
                 has that heading more than once
  live           a live glob that matches no tracked file, or only files exempt takes out, so it
                 checks nothing
  enforced_by    neither a tracked path that exists nor "none: <reason>"
  self-test      an old sentence with no refused phrase in it, or a new sentence with one
A decision that another one names in "supersedes" is not enforced: --list shows it as superseded.

MATCHING. Each line loses a leading block-quote marker ("> "), then is put in Unicode NFC and lower
case; every "*" is removed; a run of "_" is removed unless it sits between two letters or digits, so
Markdown emphasis (_x_, __x__) goes and an identifier keeps its underscores (dev_first stays
dev_first, never devfirst); all whitespace, line breaks included, collapses to one space. A refused
phrase, normalized the same way, is found as whole words: no letter, digit or "_" directly before it
or after it ("push to main" is not found in "push to maintenance"). A phrase that ends in "*" is a
stem: the text may go on after it ("ostré stránk*" finds "ostré stránky" and "ostrých" does not).
A match reports the line where it starts. Code spans keep their backticks.
A home's sentences end at ".", "!" or "?" followed by a space or the end, and also at a blank line,
a heading, a list item's marker (-, +, *, 1. or 1) followed by a space, the marker dropped), a
change of block-quote depth, a thematic break, and each table cell; fenced code in a home is not
read as sentences, so a command shown there and elsewhere is not a copy. A sentence is found in
another file as a substring of that file's normalized text.

WHERE IT READS
  --check            the tracked files (git ls-files), their content from the working tree, the
                     declaration from the working tree: what this checkout says now, before or
                     after staging; an untracked file is not read
  --check --staged   the index, as the commit will record it (git cat-file on the staged blobs):
                     the declaration as staged, and findings only for the files the commit adds,
                     changes or deletes (a copy or a pointer finding when either of its files is
                     one of them; when the commit changes a decision's home, that decision's live
                     files are all read). When the declaration itself is staged the whole index is
                     checked, because a new or changed decision applies to text already there. A
                     self-test failure is always reported. A change only in the working tree is
                     never reported here.
  --self-test        the declaration only, no git
  --list             the declaration only, no git
Text is read as UTF-8 (a byte-order mark dropped). A file read that is not UTF-8 text is NOT
CHECKED, never read as clean; a live file holding a NUL byte is binary, is not read, and is named in
the summary.

EXIT. 0 nothing found, or no declaration (nothing is printed); 1 findings; 2 NOT CHECKED: the
declaration is not valid JSON or not version 1 of the format, a required field is missing or
wrong, it is a symbolic link, not a git work tree, git failed, a file could not be read or is not
UTF-8 text, a defect in this checker (one line, never Python's exit 1, which a caller reads as
findings). The findings for the rest are still printed. Never read as clean.

Not in version 1, until a second project needs them: regular expressions, state markers, scanning
progress.json, running a project's own test. Stdlib only, no model; runs under python3 -I. Output is
sorted, so two runs over the same tree print the same bytes.
"""
import argparse
import bisect
import datetime
import json
import os
import re
import subprocess
import sys
import unicodedata

DECL = ".claude/governing-decisions.json"
MIN_SENTENCE = 60
EXCERPT = 100
GIT_TIMEOUT = 120
REGULAR = ("100644", "100755")
NAMES_SHOWN = 5

ID_RE = re.compile(r"[A-Za-z0-9-]+")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
ATX_RE = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*")
CLOSING_RE = re.compile(r"(?:^|[ \t]+)#+$")
FENCE_RE = re.compile(r" {0,3}(`{3,}|~{3,})")
UNDERSCORES = re.compile(r"_+")
BOUNDARY = re.compile(r"[.!?](?= |$)")
QUOTE_RE = re.compile(r" {0,3}>[ \t>]*")
LIST_RE = re.compile(r"[ \t]*(?:[-+*]|\d{1,9}[.)])(?:[ \t]+|$)")
RULE_RE = re.compile(r"=+|-+|(?:[-*_][ \t]*){3,}")
CELL_RE = re.compile(r"(?<!\\)\|")

KIND_ORDER = {"self-test": 0, "home": 1, "live": 2, "enforced_by": 3, "pointer": 4, "contradiction": 5,
              "copy": 6}


class NotChecked(Exception):
    """The declaration or the tree could not be read: exit 2, never read as clean."""


# --- normalization ------------------------------------------------------------------------------
def _underscore(m):
    s, a, b = m.string, m.start(), m.end()
    if a > 0 and b < len(s) and s[a - 1].isalnum() and s[b].isalnum():
        return m.group(0)          # inside a word: an identifier's underscore, kept
    return ""                      # at a word's edge: Markdown emphasis, removed


def norm_line(line):
    s = unicodedata.normalize("NFC", line.lower()).replace("*", "")
    s = UNDERSCORES.sub(_underscore, s)
    return " ".join(s.split())


def norm(text):
    return " ".join(p for p in (norm_line(x) for x in text.split("\n")) if p)


def unquote(line):
    """The line without a leading block-quote marker, so a quote wrapped over lines reads as one."""
    m = QUOTE_RE.match(line)
    return line[m.end():] if m else line


def is_word(c):
    return c.isalnum() or c == "_" or unicodedata.category(c)[0] == "M"


class Phrase:
    """A refused phrase: matched as whole words in normalized text, or as a stem when it ends in *."""

    def __init__(self, text):
        self.text = text
        self.n = norm(text)
        self.stem = text.rstrip().endswith("*")
        self.left = bool(self.n) and is_word(self.n[0])
        self.right = bool(self.n) and is_word(self.n[-1]) and not self.stem

    def offsets(self, hay):
        n, out = self.n, []
        i = hay.find(n) if n else -1
        while i >= 0:
            j = i + len(n)
            if not (self.left and i > 0 and is_word(hay[i - 1])) \
                    and not (self.right and j < len(hay) and is_word(hay[j])):
                out.append(i)
            i = hay.find(n, i + 1)
        return out


class NText:
    """Normalized text, with a map from an offset in it back to the 1-based source line."""

    def __init__(self, numbered):
        parts, self.starts, self.lines = [], [], []
        pos = 0
        for no, raw in numbered:
            n = norm_line(unquote(raw))
            if not n:
                continue
            if parts:
                pos += 1                    # the one space that joins two lines
            self.starts.append(pos)
            self.lines.append(no)
            parts.append(n)
            pos += len(n)
        self.text = " ".join(parts)

    def line_at(self, off):
        if not self.lines:
            return 1
        return self.lines[max(bisect.bisect_right(self.starts, off) - 1, 0)]

    def find_all(self, needle):
        hits, i = [], self.text.find(needle)
        while i >= 0:
            hits.append(i)
            i = self.text.find(needle, i + 1)
        return hits


def ntext(raw):
    return NText(enumerate(raw.split("\n"), 1))


# --- Markdown sections --------------------------------------------------------------------------
def code_lines(lines):
    """The indexes of fence lines and of the lines inside fenced code (an unclosed fence runs on)."""
    out, fence = set(), None
    for i, line in enumerate(lines):
        line = line.rstrip()
        if fence:
            out.add(i)
            s = line.strip()
            if s and set(s) == {fence[0]} and len(s) >= len(fence):
                fence = None
            continue
        m = FENCE_RE.match(line)
        if m:
            fence = m.group(1)
            out.add(i)
    return out


def heading_lines(lines, code):
    """(index, level, normalized text) of every ATX heading outside fenced code."""
    out = []
    for i, line in enumerate(lines):
        if i in code:
            continue
        h = ATX_RE.fullmatch(line.rstrip())
        if h:
            out.append((i, len(h.group(1)), norm(CLOSING_RE.sub("", h.group(2) or ""))))
    return out


def find_sections(lines, heading, hs):
    """(start, end) of every heading whose normalized text equals heading's. A section runs to the
    next heading of the same or a higher level."""
    want, found = norm(heading), []
    for k, (i, level, text) in enumerate(hs):
        if text == want:
            end = len(lines)
            for j, lv, _ in hs[k + 1:]:
                if lv <= level:
                    end = j
                    break
            found.append((i, end))
    return found


def section_sentences(lines, start, end, code):
    """(normalized sentence, source line) of every sentence of MIN_SENTENCE or more characters in
    the section's body, fenced code left out. A blank line, a heading (in a quote too), a list item's
    marker, a change of block-quote depth, a thematic break and a table cell end a sentence as well."""
    blocks, cur, depth = [], [], 0

    def flush():
        if cur:
            blocks.append(list(cur))
            del cur[:]

    for i in range(start + 1, end):
        if i in code:
            flush()
            continue
        line = lines[i].rstrip()
        q = QUOTE_RE.match(line)
        level = q.group(0).count(">") if q else 0
        body = line[q.end():] if q else line
        if level != depth:
            flush()
            depth = level
        if not body.strip() or RULE_RE.fullmatch(body.strip()) or ATX_RE.fullmatch(body):
            flush()
            continue
        if body.lstrip().startswith("|"):
            flush()
            blocks.extend([(i + 1, cell)] for cell in CELL_RE.split(body))
            continue
        m = LIST_RE.match(body)
        if m:
            flush()
            body = body[m.end():]
        cur.append((i + 1, body))
    flush()
    out = []
    for block in blocks:
        nt = NText(block)
        prev = 0
        for m in list(BOUNDARY.finditer(nt.text)) + [None]:
            seg = nt.text[prev:(m.start() if m else len(nt.text))]
            s = seg.strip(" ")
            if len(s) >= MIN_SENTENCE:
                out.append((s, nt.line_at(prev + len(seg) - len(seg.lstrip(" ")))))
            if m:
                prev = m.end()
    return out


# --- globs --------------------------------------------------------------------------------------
def glob_re(pattern):
    """** as a whole segment spans directories (none included); * and ? stay within a segment.
    Matching is case-sensitive, as git paths are, and * matches a leading dot."""
    parts = pattern.split("/")
    out = []
    for i, seg in enumerate(parts):
        last = i == len(parts) - 1
        if seg == "**":
            out.append(".*" if last else "(?:[^/]+/)*")
            continue
        out.append("".join("[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c) for c in seg))
        if not last:
            out.append("/")
    return re.compile("".join(out), re.DOTALL)


# --- git and the tree ---------------------------------------------------------------------------
def git(top, *args, data=None):
    try:
        p = subprocess.run(["git", "-C", top, "-c", "core.quotepath=off", *args], input=data,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=GIT_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise NotChecked("git %s did not finish within %d s" % (args[0], GIT_TIMEOUT))
    except OSError as e:
        raise NotChecked("git could not be run: %s" % e)
    if p.returncode != 0:
        raise NotChecked("git %s failed: %s" % (args[0], p.stderr.decode("utf-8", "replace").strip()))
    return p.stdout


def fsdecode(b):
    return b.decode("utf-8", "surrogateescape")


def read_text(data):
    """(text, None) for UTF-8 text, a byte-order mark dropped. Otherwise (None, (kind, why)): kind
    "binary" for bytes holding a NUL, "encoding" for text in another encoding. Never guessed."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        try:
            data.decode("utf-16")
            return None, ("encoding", "is UTF-16 text, which is not read: save it as UTF-8")
        except UnicodeDecodeError:
            pass
    if b"\0" in data:
        return None, ("binary", "holds a NUL byte, so it is binary, not text")
    bom = 3 if data.startswith(b"\xef\xbb\xbf") else 0
    try:
        return data[bom:].decode("utf-8"), None
    except UnicodeDecodeError as e:
        at = bom + e.start
        return None, ("encoding", "is not UTF-8 text (line %d, byte %d is not UTF-8): save it as UTF-8"
                      % (data.count(b"\n", 0, at) + 1, at))


def decode(data):
    """The text of UTF-8 bytes, a byte-order mark dropped; None when they are not UTF-8 text."""
    return read_text(data)[0]


def parse_batch(out):
    blobs, i = {}, 0
    while i < len(out):
        nl = out.index(b"\n", i)
        head = out[i:nl].split(b" ")
        i = nl + 1
        if len(head) == 3:
            size = int(head[2])
            blobs[head[0].decode()] = out[i:i + size]
            i += size + 1
    return blobs


class Tree:
    """The tracked files, read from the working tree (plain --check) or the index (--staged)."""

    def __init__(self, top, staged):
        self.top, self.staged = top, staged
        self.entries = {}
        for rec in git(top, "ls-files", "-s", "-z").split(b"\0"):
            if not rec:
                continue
            meta, _, path = rec.partition(b"\t")
            mode, sha, stage = meta.split(b" ")
            if stage == b"0":                       # an unmerged path cannot be committed
                self.entries[fsdecode(path)] = (mode.decode(), sha.decode())
        self.unreadable = {}                        # path -> why: NOT CHECKED
        self.binary = set()                         # read, held a NUL byte: no text
        self._text, self._why, self._nt = {}, {}, {}

    def disk(self, path):
        return os.path.join(self.top, path)

    def exists(self, path):
        """A tracked file, or a directory holding one, that is there where this run reads."""
        path = path.rstrip("/")
        cands = [path] if path in self.entries else [p for p in self.entries if p.startswith(path + "/")]
        return any(self.staged or os.path.lexists(self.disk(p)) for p in cands)

    def prefetch(self, paths):
        """With --staged, read every blob needed in ONE git cat-file --batch."""
        if not self.staged:
            return
        todo = sorted(p for p in set(paths)
                      if p not in self._text and self.entries.get(p, ("",))[0] in REGULAR)
        if not todo:
            return
        shas = sorted({self.entries[p][1] for p in todo})
        blobs = parse_batch(git(self.top, "cat-file", "--batch", data=("\n".join(shas) + "\n").encode()))
        for p in todo:
            b = blobs.get(self.entries[p][1])
            if b is None:
                self._fail(p, "could not be read: its staged content is missing")
            else:
                self._set(p, b)

    def _set(self, path, data):
        text, err = read_text(data)
        if err is None:
            self._text[path] = text
        elif err[0] == "binary":
            self.binary.add(path)
            self._text[path], self._why[path] = None, err[1] + ", which is not read"
        else:
            self._fail(path, err[1])

    def _fail(self, path, why):
        self.unreadable[path] = why
        self._text[path] = None
        self._why[path] = why

    def text(self, path):
        """The file's text, or None; why() then says why there is none."""
        if path in self._text:
            return self._text[path]
        where = "the index" if self.staged else "git"
        if path not in self.entries:
            self._text[path], self._why[path] = None, "is not tracked by %s" % where
        elif self.entries[path][0] not in REGULAR:
            self._text[path], self._why[path] = None, "is a symbolic link or a submodule, which is not read"
        elif self.staged:
            self.prefetch([path])
        else:
            full = self.disk(path)
            if os.path.islink(full) or not os.path.isfile(full):
                self._text[path], self._why[path] = None, "is tracked but not in the working tree"
            else:
                try:
                    with open(full, "rb") as f:
                        self._set(path, f.read())
                except OSError as e:
                    self._fail(path, "could not be read: %s" % (e.strerror or e))
        return self._text.get(path)

    def why(self, path):
        return self._why.get(path, "")

    def ntext(self, path):
        if path not in self._nt:
            t = self.text(path)
            self._nt[path] = ntext(t) if t is not None else None
        return self._nt[path]


# --- the declaration ----------------------------------------------------------------------------
class _Dupe(ValueError):
    pass


def _no_dupes(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise _Dupe(k)
        seen[k] = v
    return seen


def clean_path(p):
    while p.startswith("./"):
        p = p[2:]
    return p


def bad_path(p):
    return (not p or p.startswith("/") or "\\" in p
            or any(seg in ("", ".", "..") for seg in p.rstrip("/").split("/")))


def validate(raw):
    """(decisions, errors). Each decision is a dict with its fields cleaned and _enforced set.

    The engine's probe governing-decisions-declared (scripts/probes/ in syndicate-playbooks-examples)
    loads this function and parses its messages to give each fault its line: the "%s: " prefix, the
    "decisions[k]" and "\"field\"[i]" it names, 'the key "..." appears twice', 'decision X: its
    "supersedes" chain', 'the id is used twice' and 'cannot supersede itself'. Change that wording
    only together with the probe; its suite's parity section fails when the two disagree."""
    try:
        data = json.loads(raw, object_pairs_hook=_no_dupes)
    except _Dupe as e:
        return None, ["%s: the key %s appears twice in one object; JSON keeps only the last, so the "
                      "first would be lost silently" % (DECL, json.dumps(str(e), ensure_ascii=False))]
    except ValueError as e:
        return None, ["%s is not valid JSON: %s" % (DECL, e)]
    errs = []
    if not isinstance(data, dict):
        return None, ["%s must hold one JSON object" % DECL]
    if type(data.get("version")) is not int or data.get("version") != 1:
        errs.append("%s: \"version\" must be 1" % DECL)
    b = data.get("docs_budget")
    if b is not None and (type(b) is not int or b < 0):
        errs.append("%s: \"docs_budget\" must be a whole number of documents, 0 or more" % DECL)
    decisions = data.get("decisions")
    if not isinstance(decisions, list):
        return None, errs + ["%s: \"decisions\" must be a list" % DECL]

    def text_field(d, k, where):
        v = d.get(k)
        if not isinstance(v, str) or not v.strip():
            errs.append("%s: \"%s\" must be a non-empty string" % (where, k))
            return ""
        return v

    def list_field(d, k, where, required, what, normalized=False, path=False):
        v = d.get(k)
        if v is None and not required:
            return []
        if not isinstance(v, list) or (required and not v):
            errs.append("%s: \"%s\" must be a %slist of %s" % (where, k, "non-empty " if required else "", what))
            return []
        out = []
        for i, x in enumerate(v):
            if not isinstance(x, str) or not x.strip() or (normalized and not norm(x)):
                errs.append("%s: \"%s\"[%d] must be a non-empty string" % (where, k, i))
            elif path and bad_path(clean_path(x.strip())):
                errs.append("%s: \"%s\"[%d] %s must be a path relative to the repository root, with no "
                            "'..'" % (where, k, i, json.dumps(x, ensure_ascii=False)))
            else:
                out.append(clean_path(x.strip()) if path else x)
        return out

    out, ids = [], set()
    for k, d in enumerate(decisions):
        where = "%s: decisions[%d]" % (DECL, k)
        if not isinstance(d, dict):
            errs.append("%s must be an object" % where)
            continue
        ident = d.get("id")
        if not isinstance(ident, str) or not ID_RE.fullmatch(ident):
            errs.append("%s: \"id\" must be letters, digits and '-' only" % where)
            ident = None
        else:
            where += " (%s)" % ident
            if ident in ids:
                errs.append("%s: the id is used twice; ids are unique" % where)
            ids.add(ident)
        c = {"id": ident or "decisions[%d]" % k}
        for f in ("words", "record", "broke_by", "enforced_by"):
            c[f] = text_field(d, f, where)
        c["date"] = text_field(d, "date", where)
        if c["date"]:
            try:
                if not DATE_RE.fullmatch(c["date"]):
                    raise ValueError
                datetime.date.fromisoformat(c["date"])
            except ValueError:
                errs.append("%s: \"date\" must be a date, YYYY-MM-DD" % where)
        homes = d.get("homes")
        c["homes"] = []
        if not isinstance(homes, list) or not homes:
            errs.append("%s: \"homes\" must be a non-empty list of {lang, path, heading}" % where)
        else:
            langs = set()
            for i, h in enumerate(homes):
                hw = "%s: \"homes\"[%d]" % (where, i)
                if not isinstance(h, dict):
                    errs.append("%s must be an object {lang, path, heading}" % hw)
                    continue
                lang, path, heading = (text_field(h, "lang", hw), text_field(h, "path", hw),
                                       text_field(h, "heading", hw))
                if path and bad_path(clean_path(path.strip())):
                    errs.append("%s: \"path\" must be relative to the repository root, with no '..'" % hw)
                if heading and not norm(heading):
                    errs.append("%s: \"heading\" has no text once emphasis is removed" % hw)
                if lang and lang in langs:
                    errs.append("%s: a second home in the language %s; there is one home per language"
                                % (hw, json.dumps(lang, ensure_ascii=False)))
                langs.add(lang)
                c["homes"].append({"lang": lang, "path": clean_path(path.strip()), "heading": heading})
        c["pointers"] = list_field(d, "pointers", where, False, "paths", path=True)
        c["refused"] = list_field(d, "refused", where, True, "phrases", normalized=True)
        c["old"] = list_field(d, "old", where, True, "sentences", normalized=True)
        c["new"] = list_field(d, "new", where, True, "sentences", normalized=True)
        c["live"] = list_field(d, "live", where, True, "path globs", path=True)
        c["exempt"] = list_field(d, "exempt", where, False, "path globs", path=True)
        sup = d.get("supersedes")
        if sup is not None and (not isinstance(sup, str) or not ID_RE.fullmatch(sup)):
            errs.append("%s: \"supersedes\" must be a decision's id" % where)
            sup = None
        if sup is not None and sup == ident:
            errs.append("%s: a decision cannot supersede itself" % where)
        c["supersedes"] = sup
        out.append(c)

    by_id = {c["id"]: c for c in out}
    for c in out:
        seen, cur = {c["id"]}, c["supersedes"]
        while cur in by_id:
            if cur in seen:
                errs.append("%s: decision %s: its \"supersedes\" chain comes back to itself"
                            % (DECL, c["id"]))
                break
            seen.add(cur)
            cur = by_id[cur]["supersedes"]
    superseded_by = {}
    for c in out:
        if c["supersedes"]:
            superseded_by.setdefault(c["supersedes"], []).append(c["id"])
    for c in out:
        c["superseded_by"] = sorted(superseded_by.get(c["id"], []))
        c["_enforced"] = not c["superseded_by"]
    return out, sorted(set(errs))


def decl_line(raw, ident, *values, key=None):
    """The declaration's line holding one of the values, looked for after the decision's "id" (and
    after its key, when one is given); the id's line when none is found."""
    m = re.search(r'"id"\s*:\s*"%s"' % re.escape(ident), raw)
    at = m.start() if m else raw.find(json.dumps(ident))
    if at < 0:
        return None
    start = at
    if key:
        k = re.compile(r'"%s"\s*:' % re.escape(key)).search(raw, at)
        if k:
            start = k.start()
    for v in values:
        for enc in (json.dumps(v, ensure_ascii=False), json.dumps(v)):
            i = raw.find(enc, start)
            if i >= 0:
                return raw.count("\n", 0, i) + 1
    return raw.count("\n", 0, at) + 1


# --- findings -----------------------------------------------------------------------------------
def homes_text(d):
    return "; ".join("%s § %s" % (h["path"], h["heading"]) for h in d["homes"])


def supersede_text(d):
    return ("To change the decision instead, the operator's new words go into %s in the same commit "
            "as this text: a new entry with \"supersedes\": \"%s\", or this entry rewritten with the "
            "new words and date. Recorded decisions bind executors, not the operator."
            % (DECL, d["id"]))


def excerpt(s):
    return s if len(s) <= EXCERPT else s[:EXCERPT].rstrip() + "…"


def finding(kind, path, line, d, message, fix, paths, supersede=False, **extra):
    f = {"kind": kind, "path": path, "line": line, "decision": d["id"], "message": message,
         "read": "Read the decision: %s." % homes_text(d), "fix": fix,
         "supersede": supersede_text(d) if supersede else None, "_paths": sorted(set(paths))}
    f.update(extra)
    return f


def self_test(decisions, raw):
    out = []
    for d in decisions:
        phrases = [Phrase(p) for p in d["refused"]]
        for i, s in enumerate(d["old"]):
            if not any(ph.offsets(norm(s)) for ph in phrases):
                out.append(finding(
                    "self-test", DECL, decl_line(raw, d["id"], s), d,
                    "self-test: %s: old sentence %d contains none of the refused phrases: \"%s\""
                    % (d["id"], i + 1, s),
                    "Fix: an old sentence proves the refusal works, so it must contain a refused phrase "
                    "as whole words (a phrase ending in * is a stem). Add the phrase this wording uses "
                    "to \"refused\", or correct the sentence.",
                    [DECL], sentence=s))
        for i, s in enumerate(d["new"]):
            for ph in phrases:
                if ph.offsets(norm(s)):
                    out.append(finding(
                        "self-test", DECL, decl_line(raw, d["id"], s), d,
                        "self-test: %s: new sentence %d contains the refused phrase \"%s\": \"%s\""
                        % (d["id"], i + 1, ph.text, s),
                        "Fix: a sentence in the agreed shape must pass. Correct the sentence, or narrow "
                        "the refused phrase so it no longer matches the agreed wording.",
                        [DECL], phrase=ph.text, sentence=s))
    return out


def check_tree(tree, decisions, raw, touched, full):
    """(findings, files scanned, binary live files not read, whether a touched home widened the
    scope) for the enforced decisions. touched is None for a plain --check."""
    findings, scanned, skipped, widened = [], set(), set(), False
    files = sorted(p for p, (mode, _) in tree.entries.items() if mode in REGULAR and p != DECL)
    plans = []
    for d in decisions:
        live_res = [glob_re(g) for g in d["live"]]
        ex_res = [glob_re(g) for g in d["exempt"]]
        live = [p for p in files if any(r.fullmatch(p) for r in live_res)
                and not any(r.fullmatch(p) for r in ex_res)]
        for g, r in zip(d["live"], live_res):
            hit = [p for p in files if r.fullmatch(p)]
            if hit and any(not any(x.fullmatch(p) for x in ex_res) for p in hit):
                continue
            what = ("matches no tracked file (globs are case-sensitive; the declaration, symbolic links "
                    "and submodules are never read)" if not hit
                    else "matches only files that \"exempt\" takes out")
            findings.append(finding(
                "live", DECL, decl_line(raw, d["id"], g, key="live"), d,
                "live: %s: the glob \"%s\" %s, so it checks nothing" % (d["id"], g, what),
                "Fix: correct the glob in \"live\" in %s (a directory is written dir/**), or take it "
                "out." % DECL, [DECL], glob=g))
        home_paths = {h["path"] for h in d["homes"]}
        if touched is not None and not full:
            if home_paths & touched:
                widened = widened or bool(live)
            else:
                live = [p for p in live if p in touched]
        plans.append((d, live, home_paths))
    tree.prefetch([p for _, live, _ in plans for p in live]
                  + [h["path"] for d in decisions for h in d["homes"]]
                  + [p for d in decisions for p in d["pointers"]])

    for d, live, home_paths in plans:
        phrases = [Phrase(p) for p in d["refused"]]
        for path in live:
            nt = tree.ntext(path)
            if nt is None:
                if path in tree.binary:
                    skipped.add(path)
                continue
            scanned.add(path)
            for ph in phrases:
                for line in sorted({nt.line_at(off) for off in ph.offsets(nt.text)}):
                    findings.append(finding(
                        "contradiction", path, line, d,
                        "contradiction: %s: \"%s\" is wording the operator's decision of %s replaced"
                        % (d["id"], ph.text, d["date"]),
                        "Fix: rewrite this text so that it agrees with the decision.",
                        [path], supersede=True, phrase=ph.text))

        sents = []          # (sentence, its inner words, home path, home line, heading)
        for h in d["homes"]:
            path, heading = h["path"], h["heading"]
            raw_home = tree.text(path)
            if raw_home is None:
                findings.append(finding(
                    "home", path, None, d,
                    "home: %s: the home of the decision %s" % (d["id"], tree.why(path)),
                    "Fix: correct the home's \"path\" in %s, or add the file with the decision written "
                    "in full under the heading \"%s\"." % (DECL, heading), [path, DECL]))
                continue
            lines = raw_home.split("\n")
            code = code_lines(lines)
            hs = heading_lines(lines, code)
            secs = find_sections(lines, heading, hs)
            if not secs:
                findings.append(finding(
                    "home", path, None, d,
                    "home: %s: the home has no heading \"%s\"" % (d["id"], heading),
                    "Fix: the decision is written in full under a Markdown heading (# to ######) with "
                    "this text, compared in lower case without * and _ emphasis. Correct the heading "
                    "in the file or in %s." % DECL, [path, DECL]))
                continue
            if len(secs) > 1:
                findings.append(finding(
                    "home", path, secs[0][0] + 1, d,
                    "home: %s: the heading \"%s\" occurs %d times in %s (lines %s), so the decision has "
                    "no one home" % (d["id"], heading, len(secs), path,
                                     ", ".join(str(s + 1) for s, _ in secs)),
                    "Fix: make the heading unique in the file, or name the one meant in %s by a heading "
                    "text no other heading has." % DECL, [path, DECL]))
                continue
            for sent, hline in section_sentences(lines, secs[0][0], secs[0][1], code):
                sents.append((sent, frozenset(sent.split(" ")[1:-1]), path, hline, heading))
        copies = {}
        for other in (live if sents else ()):
            if other in home_paths:
                continue
            nt = tree.ntext(other)
            if nt is None:
                continue
            words = set(nt.text.split(" "))     # a sentence's inner words are whole words wherever it is
            for sent, inner, hpath, hline, heading in sents:
                if not inner <= words:
                    continue
                for off in nt.find_all(sent):
                    key = (other, nt.line_at(off), sent)
                    copies[key] = min(copies.get(key, (hpath, hline, heading)), (hpath, hline, heading))
        for (other, oline, sent), (hpath, hline, heading) in copies.items():
            findings.append(finding(
                "copy", other, oline, d,
                "copy: %s: repeats a sentence of the decision's home %s:%d (%s § %s): \"%s\""
                % (d["id"], hpath, hline, hpath, heading, excerpt(sent)),
                "Fix: the decision is written in full in one home per language. Replace the copy with "
                "a pointer that names the home heading, or say what this file needs in other words.",
                [other, hpath], supersede=True, home_path=hpath, home_line=hline, sentence=sent))

        headings = [norm(h["heading"]) for h in d["homes"]]
        for p in d["pointers"]:
            nt = tree.ntext(p)
            if nt is None:
                findings.append(finding(
                    "pointer", p, None, d,
                    "pointer: %s: the pointer file %s" % (d["id"], tree.why(p)),
                    "Fix: correct the path in \"pointers\" in %s, or add the file." % DECL,
                    [p, DECL] + sorted(home_paths)))
            elif not any(hd in nt.text for hd in headings):
                findings.append(finding(
                    "pointer", p, None, d,
                    "pointer: %s: names none of the decision's home headings" % d["id"],
                    "Fix: name the home here, as \"%s § %s\", so a reader is sent to it; or take "
                    "this file out of \"pointers\" in %s."
                    % (d["homes"][0]["path"], d["homes"][0]["heading"], DECL),
                    [p, DECL] + sorted(home_paths)))

        eb = d["enforced_by"].strip()
        line = decl_line(raw, d["id"], d["enforced_by"])
        fix = ("Fix: name the tracked file in the code that enforces the decision, or write "
               "\"none: <the reason nothing in the code can>\".")
        if eb.startswith("none:"):
            if not eb[5:].strip():
                findings.append(finding("enforced_by", DECL, line, d,
                                        "enforced_by: %s: \"none:\" gives no reason" % d["id"], fix, [DECL]))
        else:
            p = clean_path(eb)
            if bad_path(p) or not tree.exists(p):
                findings.append(finding(
                    "enforced_by", DECL, line, d,
                    "enforced_by: %s: \"%s\" is not a tracked path that exists" % (d["id"], eb),
                    fix, [DECL] + ([] if bad_path(p) else [p.rstrip("/")])))

    if touched is not None and not full:
        findings = [f for f in findings if set(f["_paths"]) & touched]
    return findings, scanned, skipped, widened


# --- output -------------------------------------------------------------------------------------
def emit(stream, text):
    """Write; a closed or full stream drops the text and never changes the exit code."""
    try:
        data = text.encode("utf-8", "surrogateescape")
    except UnicodeEncodeError:
        data = text.encode("utf-8", "replace")
    try:
        stream.buffer.write(data)
        stream.flush()
    except (AttributeError, OSError, ValueError):
        pass


def sort_key(f):
    return (f["path"], f["line"] or 0, KIND_ORDER[f["kind"]], f["decision"],
            f.get("phrase") or "", f.get("glob") or "", f.get("sentence") or "", f["message"])


def render(f):
    loc = f["path"] + (":%d" % f["line"] if f["line"] else "")
    out = ["%s: %s" % (loc, f["message"]), "  " + f["read"], "  " + f["fix"]]
    if f["supersede"]:
        out.append("  " + f["supersede"])
    return "\n".join(out) + "\n"


def public(f):
    return {k: v for k, v in f.items() if not k.startswith("_") and v is not None}


def plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def names(paths):
    paths = sorted(paths)
    more = len(paths) - NAMES_SHOWN
    return ", ".join(paths[:NAMES_SHOWN]) + (", and %d more" % more if more > 0 else "")


def listing(decisions):
    enforced = [d for d in decisions if d["_enforced"]]
    if not decisions:
        return "This project declares no governing decisions (%s lists none).\n" % DECL
    out = ["Governing decisions in %s: %d enforced, %d superseded. Read a decision's home before you "
           "write about its subject or ask the operator about it again."
           % (DECL, len(enforced), len(decisions) - len(enforced)), ""]
    for d in decisions:
        if not d["_enforced"]:
            out.append("%s, %s: superseded by %s, not enforced" % (d["id"], d["date"], ", ".join(d["superseded_by"])))
            out.append("")
            continue
        out.append("%s, %s" % (d["id"], d["date"]))
        for h in d["homes"]:
            out.append("  home:        %s § %s (%s)" % (h["path"], h["heading"], h["lang"]))
        out.append("  broke_by:    %s" % d["broke_by"])
        out.append("  enforced_by: %s" % d["enforced_by"])
        if d["supersedes"]:
            out.append("  supersedes:  %s" % d["supersedes"])
        out.append("")
    return "\n".join(out)


def public_decision(d):
    return {"id": d["id"], "date": d["date"], "words": d["words"], "record": d["record"],
            "homes": d["homes"], "broke_by": d["broke_by"], "enforced_by": d["enforced_by"],
            "supersedes": d["supersedes"], "superseded_by": d["superseded_by"], "enforced": d["_enforced"]}


# --- main ---------------------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="decision_guard.py",
        description="Refuse live text that contradicts the governing decisions this project declares "
                    "in %s. Exit 0 nothing found or nothing declared; 1 findings; 2 NOT CHECKED." % DECL)
    act = ap.add_mutually_exclusive_group()
    act.add_argument("--list", action="store_true", help="list the decisions, with what broke each one")
    act.add_argument("--check", action="store_true", help="check the tracked tree (the default)")
    act.add_argument("--self-test", action="store_true", help="check the planted sentences only")
    ap.add_argument("--staged", action="store_true", help="with --check: what the commit records")
    ap.add_argument("-C", dest="dir", default=".", help="run against another checkout")
    ap.add_argument("--json", action="store_true", help="one JSON object on stdout")
    a = ap.parse_args(argv)
    if a.staged and (a.list or a.self_test):
        ap.error("--staged goes with --check")
    mode = "list" if a.list else "self-test" if a.self_test else ("check --staged" if a.staged else "check")
    result = {"mode": mode, "declaration": DECL, "declared": False, "decisions": [], "findings": [],
              "files_checked": None, "binary_not_read": None, "scope": None, "not_checked": [], "exit": 0}

    def finish(code, text_out="", text_err=""):
        result["exit"] = code
        if a.json:
            emit(sys.stdout, json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
        else:
            if text_out:
                emit(sys.stdout, text_out)
            if text_err:
                emit(sys.stderr, text_err)
        return code

    def not_checked(reasons, text_out="", findings=()):
        result["not_checked"] = sorted(reasons)
        result["findings"] = [public(f) for f in sorted(findings, key=sort_key)]
        return finish(2, text_out, "".join("decision-guard: NOT CHECKED: %s\n" % r for r in sorted(reasons)))

    base = os.path.abspath(a.dir)
    if not os.path.isdir(base):
        return not_checked(["no such directory: %s" % a.dir])
    try:
        top, in_git = fsdecode(git(base, "rev-parse", "--show-toplevel")).rstrip("\n"), True
    except NotChecked:
        top, in_git = base, False

    tree = None
    try:
        if a.staged:
            if not in_git:
                if os.path.lexists(os.path.join(top, DECL)):
                    return not_checked(["%s is not a git work tree, so the index cannot be read" % a.dir])
                return finish(0)
            tree = Tree(top, staged=True)
            raw = tree.text(DECL) if DECL in tree.entries else None
            if raw is None and DECL in tree.entries:
                return not_checked(["%s %s" % (DECL, tree.why(DECL))])
        else:
            where = os.path.join(top, DECL)
            if os.path.islink(where):
                return not_checked(["%s is a symbolic link, which is not read" % DECL])
            try:
                with open(where, "rb") as fh:
                    data = fh.read()
            except FileNotFoundError:
                data = None
            except OSError as e:
                return not_checked(["%s could not be read: %s" % (DECL, e.strerror or e)])
            raw = None
            if data is not None:
                raw, err = read_text(data)
                if err:
                    return not_checked(["%s %s" % (DECL, err[1])])
    except NotChecked as e:
        return not_checked([str(e)])

    if raw is None:
        if a.list:
            return finish(0, "This project declares no governing decisions (%s is absent).\n" % DECL)
        return finish(0)
    result["declared"] = True
    decisions, errors = validate(raw)
    if errors:
        return not_checked(errors)
    result["decisions"] = [public_decision(d) for d in decisions]
    enforced = [d for d in decisions if d["_enforced"]]

    if a.list:
        return finish(0, listing(decisions))

    findings = self_test(enforced, raw)
    if mode == "self-test":
        findings.sort(key=sort_key)
        result["findings"] = [public(f) for f in findings]
        if findings:
            return finish(1, "".join(render(f) for f in findings),
                          "decision-guard: the self-test failed: %s.\n" % plural(len(findings), "finding"))
        return finish(0, "", "decision-guard: the self-test passed for %s.\n"
                      % plural(len(enforced), "enforced decision"))

    try:
        if not in_git:
            return not_checked(["%s is not a git work tree, so the tracked files cannot be listed" % a.dir],
                               "".join(render(f) for f in sorted(findings, key=sort_key)), findings)
        if tree is None:
            tree = Tree(top, staged=False)
        touched, full = None, True
        if a.staged:
            touched = set(fsdecode(p) for p in git(top, "diff", "--cached", "--name-only", "-z",
                                                     "--no-renames", "--no-ext-diff").split(b"\0") if p)
            full = DECL in touched
        more, scanned, skipped, widened = check_tree(tree, enforced, raw, touched, full)
        if a.staged:
            result["scope"] = ("the whole index (the declaration is staged)" if full
                               else "the staged files and the live files of the decisions whose home "
                                    "they change" if widened else "the staged files")
    except NotChecked as e:
        return not_checked([str(e)], "".join(render(f) for f in sorted(findings, key=sort_key)), findings)
    findings = sorted(findings + more, key=sort_key)
    result["files_checked"] = len(scanned)
    result["binary_not_read"] = sorted(skipped)
    result["findings"] = [public(f) for f in findings]
    out = "".join(render(f) for f in findings)
    scope = " (%s)" % result["scope"] if result["scope"] else ""
    note = ("; %s not read, binary: %s" % (plural(len(skipped), "live file"), names(skipped))
            if skipped else "")
    if tree.unreadable:
        return not_checked(["%s %s" % (p, w) for p, w in sorted(tree.unreadable.items())], out, findings)
    if findings:
        kinds = {}
        for f in findings:
            kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
        return finish(1, out, "decision-guard: %s (%s) against %s; %s checked%s%s. Make the text agree "
                      "with the decision; only the operator's new words change a decision.\n"
                      % (plural(len(findings), "finding"),
                         ", ".join("%s %d" % (k, kinds[k]) for k in sorted(kinds, key=KIND_ORDER.get)),
                         plural(len(enforced), "enforced decision"), plural(len(scanned), "file"), scope,
                         note))
    return finish(0, "", "decision-guard: nothing contradicts the %s; %s checked%s%s.\n"
                  % (plural(len(enforced), "enforced decision"), plural(len(scanned), "file"), scope, note))


if __name__ == "__main__":
    try:
        code = main()
    except SystemExit:
        raise
    except BaseException as e:  # a defect is exit 2, never Python's exit 1, which reads as findings
        try:
            sys.stderr.write("decision-guard: NOT CHECKED: a defect in the checker: %s: %s\n"
                             % (type(e).__name__, e))
        except Exception:
            pass
        code = 2
    sys.exit(code)
