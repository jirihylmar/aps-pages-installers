#!/usr/bin/env python3
"""impact-preview: before the work, what else a change to these paths has to move.

WHY THIS EXISTS. A change was finished and committed, and only afterwards did someone find the
document, the skill or the test that still described the old state (cad-designer's hand-off of
2026-12-01 on low-token operation, section 3 pattern 4 and section 5 requirement 3; the engine's
intake record docs/low-token-operation-intake-2026-12.md, row LT-5). This tool lists that footprint
BEFORE the work, from what every project already has: its tracked skills, commands, documents,
tests, the entry document's Operate and Rebuild rows, the documents it registered for
/update-progress Step 7, and the distributed checks the commit guard runs. It is advisory: it never
writes a file, changes no check, and nothing depends on its answer.

USAGE
  impact_preview.py <path or name>...   these paths, as you are about to change them (the working
                                        tree); see ARGUMENTS for a directory and a name
  impact_preview.py --staged        what the index changes against HEAD, read from the index
  impact_preview.py --diff <base>   what the working tree changes against the commit <base>
  options: --json (one JSON object), -C <dir> (run in another checkout), --cap N (default 20),
           --folder-cap N (default 8), --checker-top <dir> (decision-guard from <dir>, below)

ARGUMENTS. A path is resolved against the directory the tool runs in (-C, symbolic links resolved).
  A DIRECTORY stands for itself and for the tracked files under it: the directory is searched as a
  path (which finds it written with a trailing "/" too, since that holds it), and each tracked file
  under it is a changed path of its own. An argument that holds "://" or does not resolve inside the
  work tree (an endpoint "/api/x", a command "/refresh-accounts", a URL, a path elsewhere) is a NAME:
  searched as text exactly as given, with no check, test name or location. A path argument is also
  searched exactly as given when it differs from the path and does not hold it (scripts//x.sh).

WHAT IT LISTS, for each changed path (a rename is a deletion and an addition: both are listed)
  skills and commands   .claude/skills/*/SKILL.md, .agents/skills/*/SKILL.md, .claude/commands/*.md
                        that name the path; also the skill whose directory holds it. A superset of
                        /start-session's skill-owner grep: the same files, the same literal match
                        (grep -F), the distributed defaults .claude/distribution-manifest.json lists
                        left out.
  documents             README.md, CLAUDE.md and AGENTS.md at any depth, and the text files under
                        docs/ (.md .markdown .txt .html .htm .rst .adoc), that name the path.
                        Left out, and only counted: anything under an _archive/ or archive/
                        directory, under docs/handoff/, or with a date in its path (a dated record,
                        as docs-check reads a date): records are not kept current.
  tests                 files under a test, tests, __tests__, spec or specs directory or named as a
                        test (test_x, test-x, x_test.y, x.test.y, x.spec.y, x_spec.y) that name the
                        path, or whose own name follows it: test_<stem>, test-<stem>,
                        <stem>.test.*, <stem>_test.*, <stem>.spec.* ("-" and "_" alike, any case).
  suites that read its folder
                        test files (not data: DATA_EXT) that do not cite the path but read it with
                        every file of a folder: their text names a directory holding it as a whole
                        path of two segments or more, or the tail of one (.claude/skills/ or
                        _project-template/.claude/skills for _project-template/.claude/skills/x/
                        SKILL.md; not .claude/skills/y/..., nor a path built under it, skills/$f/,
                        nor a tail with another path written before it: $ROOT/other/.claude/skills),
                        or holds a glob (*, **, ?) that matches it or a directory holding it, from
                        any directory down, a root written as a variable or "/" left off
                        ($T/.claude/skills/*/SKILL.md). A glob needs a literal segment and a
                        wildcard one; "*" never matches a leading "."; a brace or bracket glob is
                        not read. A folder a shell variable is given (TPL="$ROOT/x/.claude") counts
                        as a whole only when the variable is used as one ("$TPL", "$TPL/$1"); when
                        every use names a path below it ("$TPL/commands/setup.md", "$TPL/$f.md"
                        with "for f in setup start-session" or f=setup before it), only those paths
                        count; handing it to another variable (export X="$TPL") is not a use.
                        Each hit is weighed on its line, and NOT counted when the line excludes it
                        (exclude, exempt, ignore, --exclude, :!, :(exclude), -not -path, -prune,
                        grep -v, .gitignore, startswith(...) ... continue, a case arm ") continue"),
                        only creates it (mkdir, touch, tee, makedirs, .mkdir(, .write_text(, a
                        redirection to it, the last operand of cp, mv, install, rsync or ln, a
                        copy call's destination), or joins it to the home (~, $HOME, ${HOME}, a
                        name holding "home"). Evidence, strongest first: root (joined to a root
                        named for the repository: ROOT, REPO_ROOT, TPL, TEMPLATE_DIR, HERE, root,
                        ...), plain (no root, or another), weak (a temporary root: a name of one
                        or two characters or holding tmp, temp, fixture, sandbox, scratch, fake,
                        mock, stub, work, dest or dst; a message: echo, printf, print, ok, bad,
                        fail, ...; a data key line "live": [...]; "x" in out; two plain words
                        before it in quotes: "... lands in docs/x/"), comment. Per suite its
                        strongest, nearest hit; listed by evidence, then nearest (a glob of the
                        file, then one level up, ...), then by path; capped at --folder-cap
                        (default 8), with the number withheld.
  operate and rebuild   the table rows of the "## Operate and Rebuild" section in CLAUDE.md or
                        AGENTS.md that name the path.
  registered            entries of the /update-progress Step 7 registry that name the path. A splice
                        block of .claude/local-overlays/update-progress.md is the registry when it
                        lands in Step 7 of the delivered .claude/commands/update-progress.md, where
                        scripts/apply-overlay.py puts it: at the FIRST line equal to its anchor in
                        the whole file; splice-before on a line after the Step 7 heading or on the
                        line that ends Step 7, splice-after on the heading or a line of Step 7. An
                        entry is a list item outside a fence whose first code span is a tracked path;
                        its documents are its code spans that are tracked paths (a glob never is).
                        The whole registry is printed once as well, because Step 7 reads each entry
                        when its condition (written in words) fits the change.
  checks                the distributed check that will look at the path:
                          progress.json                     progress-check, at commit
                          docs/** (added or changed)        docs-check, at commit (notes)
                          docs/architecture/*.png|jpg|jpeg  docs-check, at commit (refuses)
                          a live path of an enforced decision in .claude/governing-decisions.json,
                          a home, a pointer, its enforced_by file, the declaration itself
                                                            decision-guard, at commit
                          .claude/skills/<n>/SKILL.md, .agents/skills/<n>/SKILL.md,
                          .claude/commands/<n>.md           the skill-naming guard, at commit
                          CLAUDE.md, AGENTS.md              operations-check: NOT at commit, run by
                                                            /update-progress Step 7a and /repo-hygiene
  The declaration is judged by decision-guard itself: its read_text(), validate() and glob_re(),
  from the copy the commit guard runs (.claude/skills/decision-guard/decision_guard.py), compiled in
  memory so no bytecode is written. A declaration it rejects, or a checker that is missing or does
  not load, is one note, because the commit guard then refuses every commit; no decision row is
  listed then. With --checker-top <dir> the copy loaded is <dir>'s, never the checkout's: the
  estate's session hooks preview a manager's member that way (-C <member> --checker-top <manager>),
  so that no file of the member runs; this is then the one program the tool loads, and git the only
  one it starts in the checkout. git then runs none of the programs the checkout's configuration
  names either: core.fsmonitor false and core.hooksPath /dev/null, and every filter driver any
  configuration git reads there defines (git config --get-regexp ^filter., which runs nothing) with
  no process program, clean and smudge cat and not required, so git reads each file as it is; all as
  configuration of the command line's scope (GIT_CONFIG_COUNT), which wins over the checkout's own,
  and no GIT_DIR or the like inherited. Without it git ls-files runs a configured fsmonitor program
  and --diff a filter's clean program on a changed file (git 2.43, 2026-12-03).
  A file NAMES a path when it holds the path itself, or the path's name when that name is
  distinctive. The name is the file name without its extension (a directory's whole name), and a
  skill's SKILL.md is called by its skill's directory name. Distinctive: five characters or more,
  holding a letter and a "-", "_", a digit or a lower-to-upper case change (deploy-prod,
  decision_guard, UserAuth; never main, router, SKILL, README, __init__). Case-sensitive, as grep -F
  is. A file never names itself, and a file under a directory given never names that directory, so
  the superset of the old grep leaves out the changed files themselves.
At the end: which changed paths are delivered by the distribution, the registry, and how many
changed paths nothing names, with a list of them capped at --cap and the number withheld; how many
of those a folder's suites read is said there, and each listed one says so.

WHAT IT DOES NOT SEE. Only literal text: a document that describes the file in other words, a path
written relative to the document's own folder, a glob outside a test file, or a name assembled in
code is not found. A suite that reads the whole tree (git ls-files, os.walk or rglob of the root) or
a folder of one segment (scripts/, _project-template/) is not found either. The folder suites are a
heuristic: measured on the engine (SKILL.md), about one in five listed reads the path when it runs.
It does not judge meaning, does not read a project's own maps or tools (not in version 1), and does
not run any check.

WHERE IT READS. Tracked files only (git ls-files), never an untracked one. With paths or --diff,
their content in the working tree (a tracked file deleted there names nothing); with --staged, the
index (git cat-file on the staged blobs). Symbolic links and submodules are not read.

EXIT. 0 always when everything it needed was read: it is advisory, so nothing it finds is a
failure. 2 when it could not read: not a git work tree, an unknown --diff base, a file it needed
that could not be read (a permission, a missing object, an unmerged entry under --staged), a defect
in this tool (one line, never Python's exit 1). What it could read is still printed. Stdlib only, no
model; runs under python3 -I. Output is sorted, so two runs over the same tree print the same bytes.
"""
import argparse
import bisect
import datetime
import fnmatch
import json
import os
import re
import subprocess
import sys
import types

PROG = "impact-preview"
MANIFEST = ".claude/distribution-manifest.json"
DECL = ".claude/governing-decisions.json"
GD_CHECK = ".claude/skills/decision-guard/decision_guard.py"
OVERLAY = ".claude/local-overlays/update-progress.md"
UPDATE_PROGRESS = ".claude/commands/update-progress.md"
ENTRY_DOCS = ("CLAUDE.md", "AGENTS.md")
DOC_NAMES = ("README.md", "CLAUDE.md", "AGENTS.md")
DOC_EXT = (".md", ".markdown", ".txt", ".html", ".htm", ".rst", ".adoc")   # docs-check's text files
ARCHIVE_DIRS = ("_archive", "archive")
TEST_DIRS = ("test", "tests", "__tests__", "spec", "specs")
COMMON_STEMS = ("__init__", "__main__")
CAP = 20
LINES_SHOWN = 5
GIT_TIMEOUT = 120
REGULAR = ("100644", "100755")
DIRECTORY, NAME = "directory", "name"           # the status of an argument that is not one file

TEST_FILE_RE = re.compile(r"(?i)^(?:test[-_.].+|.+_tests?\.[^.]+|.+\.(?:test|spec)\.[^.]+|.+_spec\.[^.]+)$")
IMAGE_RE = re.compile(r"\.(png|jpe?g)$", re.I)            # the commit guard's: grep -qiE '\.(png|jpe?g)$'
DISTINCT_RE = re.compile(r"[-_0-9]|[a-z][A-Z]")
STEP7_RE = re.compile(r"^###[ \t]+7\.[ \t]")
STEP_END_RE = re.compile(r"^###?[ \t]")                    # the next heading of level 2 or 3 ends Step 7
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
SECTION_RE = re.compile(r"^## Operate and Rebuild[ \t]*$")  # operations-check's heading
SECTION_END_RE = re.compile(r"^#{1,2}(?:[ \t]|$)")
SEP_CELL_RE = re.compile(r"^:?-+:?$")
ITEM_RE = re.compile(r"^ {0,3}[-*+][ \t]+")
SPAN_RE = re.compile(r"`([^`\n]+)`")
EXT_RE = re.compile(r"\.[A-Za-z][A-Za-z0-9]*$")
# Copied verbatim from scripts/apply-overlay.py, as overlay-check copies it: an overlay's directive.
DIRECTIVE_RE = re.compile(
    r'^\s*<!--\s*splice-(before|after|append)(?::\s*"((?:[^"\\]|\\.)*)")?\s*-->\s*$'
)
# A date in a path, as docs-check reads one (docs_check.py, find_date): YYYY-MM-DD, YYYYMMDD, YYYY-MM.
# scripts/test-impact-preview.sh holds these three lines equal to docs_check.py's.
DATE_FULL_RE = re.compile(r"(?<!\d)((?:19|20)\d\d)([-_])(\d\d)\2(\d\d)(?!\d)")
DATE_COMPACT_RE = re.compile(r"(?<!\d)((?:19|20)\d\d)(\d\d)(\d\d)(?!\d)")
DATE_MONTH_RE = re.compile(r"(?<!\d)((?:19|20)\d\d)[-_](\d\d)(?![-_]?\d)")
# A suite that reads a folder (see "suites that read its folder"). A folder counts as a whole path:
# not inside a longer name before it, and followed by at most one "/" and then no further path, so
# .claude/skills/ counts and .claude/skills/y/SKILL.md, .claude/skills-old and .claude/skills/* do not;
# nor does a path built in code under it (.claude/skills/$f/, skills/%s/, skills/${n}, a regex's "(").
PATH_CH = rb"A-Za-z0-9_.\-"
PATH_BYTE_RE = re.compile(rb"[" + PATH_CH + rb"]")
FOLDER_END_RE = re.compile(rb"/?(?:[^" + PATH_CH + rb"/*?$%{(]|\.(?![" + PATH_CH + rb"/])|\Z)")
WILDCARD_RE = re.compile(rb"[*?]")
GLOB_TOKEN_RE = re.compile(rb"[A-Za-z0-9_.\-/*?${}~]+")
WILD_RE = re.compile(r"[*?]")
VAR_RE = re.compile(r"[${}]")
FOLDER_CAP = 8
# A test file holding data, not a suite to run (test-results.txt, a fixture's JSON).
DATA_EXT = (".txt", ".log", ".md", ".markdown", ".rst", ".adoc", ".json", ".jsonl", ".csv", ".tsv",
            ".xml", ".html", ".htm", ".out", ".snap", ".yaml", ".yml", ".toml", ".ini", ".cfg",
            ".lock", ".svg", ".png", ".jpg", ".jpeg", ".gif", ".pdf")
# How a hit on a line is weighed (Readers.weigh): what the line excludes, what it only creates, what
# only prints or holds data, a comment, and the root the folder or glob is joined to.
COMMENT_AT_RE = re.compile(rb"\s*(?:#|//|<!--)")
EXCLUDE_FLAG_RE = re.compile(
    rb"(?:--(?:exclude|ignore)[\w-]*[= ]\s*|:\([a-z,]*exclude\)|:[!^]"
    rb"|(?:-not|!)\s+-(?:i?path|i?wholename|i?name|i?regex)\s+"
    rb"|\bgrep\s+(?:-[A-Za-z]+\s+)*-[A-Za-z]*v[A-Za-z]*\s+(?:-[A-Za-z]+\s+)*)[\"']?[^\s\"']*$")
EXCLUDE_WORD_RE = re.compile(rb"(?i)(?<![-(,:\w])\w*(?:exempt|exclu[ds]|ignor)")
SEG_END_RE = re.compile(rb";|&&|\|\||\||\$\(|`|\b(?:then|do|else)\b")
COMMAND_RE = re.compile(rb"\s*(?:[(!{]\s*)*(?:[A-Za-z_]\w*=\S*\s+)*"
                        rb"(?:(?:sudo|command|exec|env|timeout\s+\S+)\s+)*([A-Za-z_][\w.\-]*)")
CREATE_RE = re.compile(rb"\bmkdir\b|makedirs\(|\.touch\(|\.write_(?:text|bytes)\(")
COPY_CALL_RE = re.compile(rb"\b(?:copytree|copy2?|copyfile|move|symlink)\(")
REDIRECT_RE = re.compile(rb"(?<![0-9&])>{1,2}\s*[^\s<>|;&]*$")
LAST_WORD_RE = re.compile(rb"[^\s\"']*[\"']?\s*(?:$|#|[0-9]?>)")
DATA_LINE_RE = re.compile(rb"\s*[\[{(]?\s*[\"'][\w.\-]+[\"']\s*:")
WORD_BEFORE_RE = re.compile(rb"[^\s(=,\[<>`;|&]*$")
ROOT_VAR_RE = re.compile(rb"\$\{?([A-Za-z_]\w*)\}?/|\{([A-Za-z_][\w.]*)\}/|(~)")
ROOT_ARG_RE = re.compile(rb"([A-Za-z_]\w*)(?:\(\))?\s*[,/+]\s*[rbfuRBFU]{0,2}[\"']$")
DEFAULT_RE = re.compile(rb"^\$\{[A-Za-z_]\w*:?[-=]")       # ${CLAUDE_SKILLS_ROOT:-$ROOT/...}
MESSAGE_RE = re.compile(rb"(?:^|[\s;)(&|])(?:echo|printf|print|ok|bad|fail|pass|die|warn|note|log|say"
                        rb"|info|error)\s*\(?\s*[rbfu]{0,2}[\"']")
PROSE_RE = re.compile(rb"(?:(?<![^\s\"'(])[A-Za-z][a-z']*[,:;]?[ \t]+){2,}$")   # "... loose in docs/x/"
MEMBER_RE = re.compile(rb"[^\s\"']*[\"']\s+(?:not\s+)?in\b")     # ".claude/skills/*/" in out
TEMP_NAME_RE = re.compile(r"tmp|temp(?!lat)|fixture|sandbox|scratch|fake|mock|stub|work|dest|dst")
REPO_NAME_RE = re.compile(r"root|repo|tpl|template|engine|here|top|project|src|source|canon")
# A folder that ends the value a shell variable is given (TPL="$ROOT/_project-template/.claude"), and
# each use of the variable: "$TPL/commands/setup.md" names one file under it, "$TPL", "$TPL/$f" or
# "$TPL"/* the folder as a whole.
ASSIGN_RE = re.compile(rb"(?:^|[\s;(])(?:(?:local|export|readonly|declare(?:\s+-\w+)*)\s+)?"
                       rb"([A-Za-z_]\w*)=[^\s;]*$")
VALUE_END_RE = re.compile(rb"/?[\"'}]*(?:[\s;)]|$)")
USE_SUFFIX_RE = re.compile(rb"/((?:[A-Za-z0-9_.\-/]|\$(?:\{[A-Za-z_]\w*\}|[A-Za-z_]\w*))+)")
USE_VAR_RE = re.compile(rb"\$(?:\{([A-Za-z_]\w*)\}|([A-Za-z_]\w*))")
LOOP_WORD_RE = re.compile(rb"[A-Za-z0-9_.\-/]+")
STRONG, PLAIN, WEAK, COMMENT = 0, 1, 2, 3       # a hit's evidence, strongest first
EVIDENCE = ("root", "plain", "weak", "comment")
CUT = (b",", b"[", b"]")

# The distributed checks, and the path each one looks at. scripts/test-impact-preview.sh pins every
# "commit" row to the commit guard (_project-template/.claude/hooks/pre-commit), runs the guard on
# fixture commits for the skill-naming and decision-guard rows, and pins the operations-check row to
# /update-progress Step 7a, so a change to either fails it.
AT_COMMIT = "commit"
EFFECT = {
    "progress": ("progress-check", AT_COMMIT,
                 "refuses a progress.json that loses data or breaks append-only; notes warnings"),
    "docs": ("docs-check", AT_COMMIT,
             "notes what docs/ should not hold (a phase or session name, an unmarked dated record)"),
    "diagram": ("docs-check", AT_COMMIT, "refuses an architecture image too large to read"),
    "operations": ("operations-check", "not at commit: /update-progress Step 7a and /repo-hygiene",
                   "reports an Operate and Rebuild row that names what git does not hold"),
    "naming": ("skill naming", AT_COMMIT,
               "refuses a new skill or command name that lacks the -<project code> suffix; notes "
               "frontmatter an executor may not read"),
    "decl": ("decision-guard", AT_COMMIT,
             "checks the whole index against the declaration; refuses a commit that removes it"),
}


class CannotRun(Exception):
    """The preview as a whole cannot run: exit 2."""


# --- git ----------------------------------------------------------------------------------------
# Over another repository (--checker-top), git runs none of the programs its configuration names, and
# never where an inherited GIT_DIR or the like would point it.
FOREIGN_KEYS = (("core.fsmonitor", "false"), ("core.hooksPath", "/dev/null"))
GIT_PLACE = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
             "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_PREFIX")
FILTER_KEY = re.compile(r"^filter\.(.+)\.(?:clean|smudge|process|required)$", re.S)


class Git(object):
    def __init__(self, cwd, env=None):
        self.cwd = cwd
        self.env = env if env is not None else dict(os.environ, GIT_OPTIONAL_LOCKS="0",
                                                    GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1")

    def run(self, args, data=None, ok=(0,)):
        try:
            p = subprocess.run(["git", "-C", self.cwd, "-c", "core.quotepath=off"] + list(args),
                               input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               env=self.env, timeout=GIT_TIMEOUT)
        except subprocess.TimeoutExpired:
            raise CannotRun("git %s did not finish within %d s" % (args[0], GIT_TIMEOUT))
        except OSError as exc:
            raise CannotRun("cannot run git: %s" % exc)
        if p.returncode not in ok:
            err = p.stderr.decode("utf-8", "replace").strip().splitlines()
            raise CannotRun("git %s failed (exit %d)%s" % (
                " ".join(args[:2]), p.returncode, ": " + err[-1] if err else ""))
        return p.stdout, p.returncode

    def text(self, args, ok=(0,)):
        out, rc = self.run(args, ok=ok)
        return decode(out).strip(), rc


def decode(raw):
    return raw.decode("utf-8", "surrogateescape")


def config_env(env, keys):
    """env with keys [(name, value)] added as configuration of the command line's scope, after any
    GIT_CONFIG_COUNT the environment already carries."""
    env = dict(env)
    try:
        n = max(int(env.get("GIT_CONFIG_COUNT") or 0), 0)
    except ValueError:
        n = 0
    for i, (k, v) in enumerate(keys, n):
        env["GIT_CONFIG_KEY_%d" % i], env["GIT_CONFIG_VALUE_%d" % i] = k, v
    env["GIT_CONFIG_COUNT"] = str(n + len(keys))
    return env


def foreign_env(top=None):
    """The environment of git over another repository's checkout (--checker-top): FOREIGN_KEYS and no
    GIT_DIR or the like inherited; given its top, also every filter driver the configuration git reads
    there defines, without its programs (no process, clean and smudge cat, not required). Reading the
    configuration runs nothing."""
    env = {k: v for k, v in os.environ.items() if k not in GIT_PLACE}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1")
    keys = list(FOREIGN_KEYS)
    if top is None:
        return config_env(env, keys)
    out, rc = Git(top, config_env(env, keys)).run(
        ["config", "-z", "--name-only", "--get-regexp", r"^filter\."], ok=(0, 1))
    drivers = []
    for name in split_z(out) if rc == 0 else []:
        m = FILTER_KEY.match(name)
        if m and m.group(1) not in drivers:
            drivers.append(m.group(1))
    for drv in drivers:
        keys += [("filter.%s.process" % drv, ""), ("filter.%s.clean" % drv, "cat"),
                 ("filter.%s.smudge" % drv, "cat"), ("filter.%s.required" % drv, "false")]
    return config_env(env, keys)


def locate(cwd, foreign=False):
    """The Git of cwd's work tree; foreign (--checker-top): in foreign_env, so that git runs none of
    the programs that repository's configuration names."""
    if not os.path.isdir(cwd):
        raise CannotRun("no such directory: %s" % cwd)
    git = Git(cwd, foreign_env() if foreign else None)
    try:
        inside, _ = git.text(["rev-parse", "--is-inside-work-tree"])
    except CannotRun:
        raise CannotRun("not a git repository: %s" % os.path.abspath(cwd))
    if inside != "true":
        raise CannotRun("not a git work tree: %s" % os.path.abspath(cwd))
    top, _ = git.text(["rev-parse", "--show-toplevel"])
    return Git(top, foreign_env(top) if foreign else None)


def split_z(raw):
    return [decode(x) for x in raw.split(b"\0") if x]


def name_status(raw):
    """git diff --name-status -z: [(path, status letter)]."""
    parts = split_z(raw)
    return [(parts[i + 1], parts[i][:1]) for i in range(0, len(parts) - 1, 2)]


# --- the tracked tree ---------------------------------------------------------------------------
class Tree(object):
    """The tracked files (the index), read from the working tree or, staged, from the index."""

    def __init__(self, git, staged):
        self.git, self.staged = git, staged
        self.entries, self.unmerged = {}, set()
        out, _ = git.run(["ls-files", "-s", "-z"])
        for rec in split_z(out):
            meta, _, path = rec.partition("\t")
            mode, oid, stage = meta.split(" ")
            if stage != "0":
                self.unmerged.add(path)
            self.entries.setdefault(path, (mode, oid))
        self.paths = sorted(self.entries)
        self.not_read = {}

    def under(self, d):
        """The tracked paths under the directory d ("." is the whole tree)."""
        if d == ".":
            return list(self.paths)
        i = bisect.bisect_left(self.paths, d + "/")
        out = []
        while i < len(self.paths) and self.paths[i].startswith(d + "/"):
            out.append(self.paths[i])
            i += 1
        return out

    def tracked(self, p):
        """Whether p is a tracked file, or a directory holding one."""
        p = p.strip()
        while p.startswith("./"):
            p = p[2:]
        p = p.rstrip("/")
        return bool(p) and (p in self.entries or bool(self.under(p)))

    def read(self, paths):
        """{path: bytes} for the regular files among paths; what could not be read goes in not_read."""
        got = {}
        want = [p for p in sorted(set(paths)) if p in self.entries]
        if self.staged:
            oids = []
            for p in want:
                mode, oid = self.entries[p]
                if p in self.unmerged:
                    self.not_read[p] = "unmerged in the index: resolve it and git add it first"
                elif mode in REGULAR:
                    oids.append((p, oid))
            if oids:
                out, _ = self.git.run(["cat-file", "--batch"],
                                      data="".join(o + "\n" for _, o in oids).encode())
                pos = 0
                for p, oid in oids:
                    end = out.index(b"\n", pos)
                    head = out[pos:end].split(b" ")
                    pos = end + 1
                    if len(head) < 3 or head[1] != b"blob":
                        self.not_read[p] = "the staged blob %s is missing from the object store" % oid
                        continue
                    size = int(head[2])
                    got[p] = out[pos:pos + size]
                    pos += size + 1
            return got
        top = self.git.cwd
        for p in want:
            if self.entries[p][0] not in REGULAR:
                continue                    # a symbolic link or a submodule: never read
            full = os.path.join(top, p)
            if os.path.islink(full):
                continue
            try:
                with open(full, "rb") as fh:
                    got[p] = fh.read()
            except (FileNotFoundError, NotADirectoryError, IsADirectoryError):
                continue                    # deleted in the working tree: it names nothing now
            except OSError as exc:
                self.not_read[p] = exc.strerror or type(exc).__name__
        return got


# --- what a path is called ----------------------------------------------------------------------
def stem_of(path):
    """The path's name: its file name without the extension; a skill's SKILL.md is called by its
    skill's directory name."""
    parts = path.split("/")
    if len(parts) == 4 and parts[0] in (".claude", ".agents") and parts[1] == "skills" \
            and parts[3] == "SKILL.md":
        return parts[2]
    return os.path.splitext(parts[-1])[0]


def name_of(rec):
    """What a changed path is called: a file's stem, a directory's whole name; a name has none."""
    if rec["status"] == NAME:
        return None
    if rec["status"] == DIRECTORY:
        return rec["path"].rsplit("/", 1)[-1]
    return stem_of(rec["path"])


def distinctive(stem):
    """A file name worth searching for on its own: see the docstring."""
    return (len(stem) >= 5 and stem not in COMMON_STEMS and re.search(r"[A-Za-z]", stem) is not None
            and DISTINCT_RE.search(stem) is not None)


def needles_of(rec):
    """[(text, 'path' or 'name')]: the path, then the argument as given where it can find more,
    then the distinctive name."""
    out = [(rec["path"], "path")]
    for raw in rec.get("given", ()):
        if not any(n in raw for n, _ in out):    # text that holds a needle finds no line it misses
            out.append((raw, "path"))
    s = name_of(rec)
    if s is not None and distinctive(s) and s != rec["path"]:
        out.append((s, "name"))
    return out


def find_date(text):
    """Whether text carries a date, as docs-check reads one (valid days and months only)."""
    for m in DATE_FULL_RE.finditer(text):
        if real_day(int(m.group(1)), int(m.group(3)), int(m.group(4))):
            return True
    for m in DATE_COMPACT_RE.finditer(text):
        if real_day(int(m.group(1)), int(m.group(2)), int(m.group(3))):
            return True
    return any(1 <= int(m.group(2)) <= 12 for m in DATE_MONTH_RE.finditer(text))


def real_day(y, mo, d):
    try:
        datetime.date(y, mo, d)
    except ValueError:
        return False
    return True


# --- which files are which ----------------------------------------------------------------------
def is_skill_file(p):
    parts = p.split("/")
    if len(parts) == 4 and parts[0] in (".claude", ".agents") and parts[1] == "skills" \
            and parts[3] == "SKILL.md":
        return True
    return len(parts) == 3 and parts[:2] == [".claude", "commands"] and parts[2].endswith(".md")


def document_kind(p):
    """'current', 'not-current' or None (not a document)."""
    parts = p.split("/")
    base = parts[-1]
    if not (base in DOC_NAMES or (parts[0] == "docs" and len(parts) > 1
                                  and base.lower().endswith(DOC_EXT))):
        return None
    if any(seg in ARCHIVE_DIRS for seg in parts[:-1]) or parts[:2] == ["docs", "handoff"] \
            or any(find_date(seg) for seg in parts):
        return "not-current"
    return "current"


def is_test(p):
    parts = p.split("/")
    return any(seg in TEST_DIRS for seg in parts[:-1]) or TEST_FILE_RE.match(parts[-1]) is not None


def fold(s):
    return s.lower().replace("-", "_")


def test_named_for(test_path, stem):
    """Whether the test's own file name follows the stem (test_<stem>, <stem>.test.*, ...)."""
    if stem is None or len(stem) < 2:
        return False
    t, s = fold(test_path.rsplit("/", 1)[-1]), fold(stem)
    if t.startswith("test_" + s):
        rest = t[len("test_" + s):]
        return rest == "" or rest[0] in "._"
    return any(t.startswith(s + mid) for mid in (".test.", "_test.", ".spec."))


def skill_holding(p):
    """The SKILL.md of the skill directory that holds p, or None."""
    parts = p.split("/")
    if len(parts) >= 4 and parts[0] in (".claude", ".agents") and parts[1] == "skills":
        own = "/".join(parts[:3]) + "/SKILL.md"
        return None if own == p else own
    return None


# --- searching ----------------------------------------------------------------------------------
class Text(object):
    def __init__(self, data):
        self.data = data
        self._nl = None

    def lines_of(self, needle):
        """The line numbers on which needle (bytes) occurs."""
        d = self.data
        i = d.find(needle)
        if i < 0:
            return []
        if self._nl is None:
            self._nl = [m.start() for m in re.finditer(b"\n", d)]
        nl, out = self._nl, []
        while i >= 0:
            k = bisect.bisect_left(nl, i)
            out.append(k + 1)
            i = d.find(needle, nl[k] + 1) if k < len(nl) else -1
        return out

    def line_at(self, i):
        """The line number of the byte offset i."""
        if self._nl is None:
            self._nl = [m.start() for m in re.finditer(b"\n", self.data)]
        return bisect.bisect_left(self._nl, i) + 1


def search(text, needles):
    """(sorted line numbers, set of 'path'/'name') where the needles occur: 'name' only when the
    name is on a line no path needle is, since the name is part of the path."""
    lines, by = set(), set()
    for n, kind in needles:
        found = set(text.lines_of(n.encode("utf-8", "surrogateescape")))
        if found - lines:
            by.add(kind)
        lines |= found
    return sorted(lines), by


def item(path, lines=(), by=()):
    lines = sorted(lines)
    return {"path": path, "lines": lines[:LINES_SHOWN], "more_lines": max(0, len(lines) - LINES_SHOWN),
            "by": sorted(by)}


# --- suites that read a changed path's folder ---------------------------------------------------
def glob_of(token):
    """(segments, directories only) for a glob this reads, or None: see the docstring."""
    t = token.rstrip(".")                   # a sentence's full stop
    if "/" not in t or not WILD_RE.search(t):
        return None
    segs = t.split("/")
    while segs and (segs[0] in ("", ".", "..") or VAR_RE.search(segs[0])):
        segs.pop(0)                         # the root: "/", "./", a variable ($T, ${ROOT})
    dirs_only = bool(segs) and segs[-1] == ""
    if dirs_only:
        segs.pop()                          # a trailing "/": a glob of directories
    if len(segs) < 2 or any(s in ("", ".", "..") or VAR_RE.search(s) for s in segs):
        return None
    wild = [WILD_RE.search(s) is not None for s in segs]
    if all(wild) or not any(wild):
        return None
    return tuple(segs), dirs_only


def glob_text(glob):
    return "/".join(glob[0]) + ("/" if glob[1] else "")


def in_comment(before):
    """(whether a "#" outside quotes, at the start of the line or after a blank, comes before the hit,
    where the quoted text the hit is in starts, or -1)."""
    q, at = 0, -1
    for k, ch in enumerate(before):
        if q:
            q, at = (0, -1) if ch == q else (q, at)
        elif ch in (34, 39):
            q, at = ch, k + 1
        elif ch == 35 and (k == 0 or before[k - 1] in (32, 9)):
            return True, -1
    return False, at


def copy_destination(seg):
    """Whether seg ends inside the second argument of a copy call (shutil.copytree(src, <here>)."""
    for m in COPY_CALL_RE.finditer(seg):
        depth = 0
        for ch in seg[m.end():]:
            if ch in (40, 91):              # ( [
                depth += 1
            elif ch in (41, 93):
                depth -= 1
                if depth < 0:
                    break                   # the call ended before the hit
            elif ch == 44 and depth == 0:   # ,
                return True
    return False


def root_kind(name):
    """'home', 'temp', 'repo' or None for the root a folder or glob is joined to: see the docstring."""
    if name is None:
        return None
    n = name.lower()
    if n == "~" or "home" in n:
        return "home"
    if len(n) <= 2 or TEMP_NAME_RE.search(n):
        return "temp"
    return "repo" if REPO_NAME_RE.search(n) else None


def weigh(text, i, j):
    """(evidence, line, above) for the folder or glob a test's text holds at bytes i..j, or None when
    its line excludes it, only creates it, or it is under the home: see "suites that read its folder".
    above: the segments written between its root and it ("_project-template" in
    "$ROOT/_project-template/.claude/skills"), None when a variable or wildcard is among them."""
    d = text.data
    start = d.rfind(b"\n", 0, i) + 1
    end = d.find(b"\n", j)
    end = len(d) if end < 0 else end
    line, before, after = d[start:end], d[start:i], d[j:end]
    if EXCLUDE_FLAG_RE.search(before) or EXCLUDE_WORD_RE.search(before) or b".gitignore" in line \
            or (b"startswith(" in before and b"continue" in after) \
            or re.match(rb"[^\s\"']*[\"']?\s*(?:-prune\b|\)\s*continue\b)", after):
        return None                         # the line excludes it
    cut = [m.end() for m in SEG_END_RE.finditer(before)]
    seg = before[cut[-1] if cut else 0:]
    m = SEG_END_RE.search(after)
    seg_after = after[:m.start()] if m else after
    c = COMMAND_RE.match(seg)
    cmd = c.group(1).rsplit(b".", 1)[-1].lower() if c else b""
    if cmd in (b"mkdir", b"touch", b"tee", b"makedirs") or CREATE_RE.search(seg + seg_after) \
            or (cmd in (b"cp", b"mv", b"install", b"rsync", b"ln") and LAST_WORD_RE.match(seg_after)) \
            or copy_destination(seg) or REDIRECT_RE.search(before):
        return None                         # the line only creates it, or writes into it
    word = DEFAULT_RE.sub(b"", WORD_BEFORE_RE.search(before).group().replace(b'"', b"").replace(b"'", b""))
    m = ROOT_VAR_RE.match(word + d[i:j])
    rest = decode(word[m.end():] if m and m.end() <= len(word) else word)
    above = None if re.search(r"[$*?{}\[\]]", rest) else \
        tuple(x for x in rest.split("/") if x not in ("", ".", ".."))
    if m:
        name = decode(m.group(1) or m.group(2) or m.group(3))
    else:
        m = None if word else ROOT_ARG_RE.search(before)
        name = decode(m.group(1)) if m else None
    kind = root_kind(name)
    if kind == "home":
        return None                         # the home's folder, not the repository's
    comment, quoted = in_comment(before)
    if COMMENT_AT_RE.match(line) or comment:
        evidence = COMMENT
    elif kind == "temp" or MESSAGE_RE.search(seg) or DATA_LINE_RE.match(line) or MEMBER_RE.match(after) \
            or (quoted >= 0 and PROSE_RE.search(before, quoted)):
        evidence = WEAK
    else:
        evidence = STRONG if kind == "repo" else PLAIN
    return evidence, text.line_at(i), above


def shell_values(d, text, at, depth=2):
    """The literal paths text (commands/$f.md) stands for at byte at of d: each $VAR or ${VAR} in it
    replaced by the values of VAR's nearest binding before at, a "for VAR in w1 w2; do" or a VAR=w,
    whose own variables are resolved the same way, two deep. None when one is not literal."""
    out, pos = [b""], 0
    for m in USE_VAR_RE.finditer(text):
        vals = None if depth <= 0 else var_values(d, m.group(1) or m.group(2), at, depth - 1)
        if vals is None or len(out) * len(vals) > 64:
            return None
        out = [x + text[pos:m.start()] + v for x in out for v in vals]
        pos = m.end()
    out = [x + text[pos:] for x in out]
    return out if all(LOOP_WORD_RE.fullmatch(x) for x in out) else None


def var_values(d, name, at, depth):
    """The values of the nearest binding of the shell variable name before byte at, or None."""
    n, head, best = re.escape(name), d[:at], None
    for m in re.finditer(rb"\bfor\s+" + n + rb"\s+in\s+([^;\n]*?)\s*(?:;|\n)\s*do\b", head):
        best = (m.start(), m.group(1).split())
    for m in re.finditer(rb"(?:^|[\s;(])(?:(?:local|export|readonly)\s+)?" + n + rb"=(\S*)", head):
        if best is None or m.start() > best[0]:
            best = (m.start(), [m.group(1).rstrip(b";")])
    if best is None:
        return None
    out = []
    for w in best[1]:
        vals = shell_values(d, w.strip(b"\"'"), best[0], depth)
        if vals is None:
            return None
        out += vals
    return sorted(set(out))


def glob_tokens(text):
    """{glob: (evidence, line)} for each glob a test file's text holds, its strongest hit, read only on
    lines with a wildcard. A token cut at "," "[" or "]" is a brace or bracket glob cut short, never
    read as the broader glob that is left."""
    d, out, done = text.data, {}, -1
    for m in WILDCARD_RE.finditer(d):
        if m.start() < done:
            continue                        # this line was read already
        start = d.rfind(b"\n", 0, m.start()) + 1
        done = d.find(b"\n", m.start())
        done = len(d) if done < 0 else done
        for t in GLOB_TOKEN_RE.finditer(d, start, done):
            tok = t.group()
            if b"/" not in tok or not WILDCARD_RE.search(tok):
                continue
            if d[t.start() - 1:t.start()] in CUT or d[t.end():t.end() + 1] in CUT:
                continue                    # {skills,commands}/*/x or [ab]*/x, cut short
            g = glob_of(decode(tok))
            w = None if g is None else weigh(text, t.start(), t.end())
            if w is not None and (g not in out or w[:2] < out[g]):
                out[g] = w[:2]
    return out


def seg_match(pat, segs):
    """Whether the glob segments pat match the path segments segs, as a shell does: "*" and "?" in
    one segment, "**" across any number, and never a leading "." unless the pattern writes it."""
    if not pat:
        return not segs
    if pat[0] == "**":
        return any(seg_match(pat[1:], segs[i:]) for i in range(len(segs) + 1)
                   if not any(s.startswith(".") for s in segs[:i]))
    return bool(segs) and (pat[0].startswith(".") or not segs[0].startswith(".")) \
        and fnmatch.fnmatchcase(segs[0], pat[0]) and seg_match(pat[1:], segs[1:])


def glob_levels(glob, parts):
    """How far above the file the glob's match ends (0 the file, 1 its directory, ...), matching from
    any directory down; None when it matches neither the file nor a directory holding it."""
    segs, dirs_only = glob
    deep = "**" in segs
    for end in range(len(parts) - (1 if dirs_only else 0), 0, -1):
        for start in (range(end) if deep else [end - len(segs)]):
            if start >= 0 and seg_match(segs, parts[start:end]):
                return len(parts) - end
    return None


def folder_needles(parts):
    """{folder: levels above the file} for each directory holding the path, whole and each tail of
    two segments or more, nearest first."""
    out = {}
    for k in range(len(parts) - 1, 1, -1):
        for s in range(k - 1):
            out.setdefault("/".join(parts[s:k]), len(parts) - k)
    return out


class Readers(object):
    """The test files that read a changed path with the rest of a folder: by a glob, or by naming the
    folder. Each test is read for globs once, and each folder searched once, whatever the paths. A test
    file that holds data (DATA_EXT: test-results.txt, a fixture's JSON) is not a suite."""

    def __init__(self, tests, texts):
        self.tests = [t for t in tests if t in texts and not t.lower().endswith(DATA_EXT)]
        self.texts, self._globs, self._named = texts, None, {}

    def globs(self):
        if self._globs is None:
            self._globs = {}
            for t in self.tests:
                for g, w in sorted(glob_tokens(self.texts[t]).items()):
                    self._globs.setdefault(g, {})[t] = w
        return self._globs

    def naming(self, folder):
        """{test: {(above, suffix): (evidence, line, above)}} for the tests whose text names folder as a
        whole path, the strongest hit of each: above, what is written before the folder (weigh);
        suffix "" when the folder is read whole, a path below it when a variable given the folder is
        only ever used for that path ("$TPL/commands/setup.md")."""
        if folder not in self._named:
            raw, hits = folder.encode("utf-8", "surrogateescape"), {}
            for t in self.tests:
                d = self.texts[t].data
                i = d.find(raw)
                while i >= 0:
                    if not (i and PATH_BYTE_RE.match(d, i - 1)) and FOLDER_END_RE.match(d, i + len(raw)):
                        w = weigh(self.texts[t], i, i + len(raw))
                        for suffix, w in ([] if w is None else self.uses(t, d, i, i + len(raw), w)):
                            got, key = hits.setdefault(t, {}), (w[2], suffix)
                            if key not in got or w[:2] < got[key][:2]:
                                got[key] = w
                    i = d.find(raw, i + 1)
            self._named[folder] = hits
        return self._named[folder]

    def uses(self, t, d, i, j, w):
        """[(suffix, (evidence, line, above))] for a folder named at bytes i..j: [("", w)] unless it
        ends the value a shell variable is given and every use of that variable names a path below it."""
        start = d.rfind(b"\n", 0, i) + 1
        m = ASSIGN_RE.search(d[start:i])
        if m is None or not VALUE_END_RE.match(d, j):
            return [("", w)]
        name = re.escape(m.group(1))
        out = []
        for u in re.finditer(rb"\$(\{)?" + name + rb"(?![A-Za-z0-9_])", d):
            k = u.end()
            if u.group(1):
                if d[k:k + 1] != b"}":
                    return [("", w)]        # ${TPL:-...}, ${TPL%/*}: the folder as a whole
                k += 1
            if d[k:k + 1] != b"/" and ASSIGN_RE.search(d[d.rfind(b"\n", 0, u.start()) + 1:u.start()]):
                continue                    # export ESTATE_PROBE_DIR="$PDIR": handed on, not read
            s = USE_SUFFIX_RE.match(d, k)
            paths = None if s is None or d[s.end():s.end() + 1] in (b"$", b"*", b"?", b"{", b"[", b"(", b"%") \
                else shell_values(d, s.group(1), u.start())
            paths = None if paths is None else [decode(x) for x in paths]
            if paths is None or any(x in (".", "..", "") for p in paths for x in p.strip("/").split("/")):
                return [("", w)]            # "$TPL", "$TPL/$1", "$TPL"/*: the folder as a whole
            uw = weigh(self.texts[t], u.start(), s.end())
            if uw is not None:
                out += [(p.strip("/"), (uw[0], uw[1], w[2])) for p in paths]
        return out if out else [("", w)]    # handed on and never used here: the folder as a whole

    def of(self, path, skip):
        """[{'path', 'line', 'via', 'levels', 'evidence'}], the strongest evidence first, then the
        nearest, then by path; skip(test) leaves one out."""
        parts, best = path.split("/"), {}

        def offer(t, cand):
            if not skip(t) and (t not in best or cand < best[t]):
                best[t] = cand

        for g, where in sorted(self.globs().items()):
            lv = glob_levels(g, parts)
            if lv is not None:
                for t, w in where.items():  # per test: the nearest, the strongest, a glob, the first
                    offer(t, (lv, w[0], 0, w[1], -len(glob_text(g)), glob_text(g)))  # line, the longest
        for folder, lv in folder_needles(parts).items():
            below = parts[len(parts) - lv:]
            at = len(parts) - lv - folder.count("/") - 1        # where the folder starts in the path
            for t, got in self.naming(folder).items():
                for (above, suffix), w in got.items():
                    if above and tuple(parts[max(0, at - len(above)):at]) != above:
                        continue                # "$ROOT/other/x/y" names other's x/y, not this one
                    s = suffix.split("/") if suffix else []
                    if below[:len(s)] == s:     # the folder itself, or a path below it that is this
                        via = folder + ("/" + suffix if suffix else "")     # path or holds it
                        offer(t, (lv - len(s), w[0], 1, w[1], -len(via), via))
        return [{"path": t, "line": b[3], "via": b[5], "levels": b[0], "evidence": EVIDENCE[b[1]]}
                for t, b in sorted(best.items(), key=lambda x: (x[1][1], x[1][0], x[0]))]


# --- the entry document's Operate and Rebuild rows ------------------------------------------------
def operate_rows(text):
    """[(line number, label, line text)] for each table row of each Operate and Rebuild section."""
    rows, inside, fence = [], False, None
    for n, line in enumerate(text.lstrip("﻿").splitlines(), 1):
        m = FENCE_RE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
                    and not line[m.end():].strip():
                fence = None
            continue
        if m:
            fence = m.group(1)              # a fenced block quotes the section; it is not the section
            continue
        if SECTION_RE.match(line):
            inside = True
            continue
        if inside and SECTION_END_RE.match(line):
            inside = False
        if inside and line.lstrip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and all(SEP_CELL_RE.match(c.replace(" ", "")) for c in cells):
                continue
            label = re.sub(r"\s+", " ", cells[0].replace("*", "").replace("`", "")).strip()
            rows.append((n, label, line))
    return rows


# --- the /update-progress Step 7 registry -------------------------------------------------------
def split_lines(text):
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def closes(fence, m, line):
    return m is not None and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) \
        and not line[m.end():].strip()


def step7_bounds(lines):
    """(index of the Step 7 heading, index of the line that ends Step 7 or len(lines)), or None.
    A line in a fence is never a heading."""
    head, fence = None, None
    for i, line in enumerate(lines):
        m = FENCE_RE.match(line)
        if fence:
            if closes(fence, m, line):
                fence = None
            continue
        if m:
            fence = m.group(1)              # a fenced line is never a heading that ends Step 7
            continue
        if head is None:
            if STEP7_RE.match(line):
                head = i
        elif STEP_END_RE.match(line):
            return head, i
    return None if head is None else (head, len(lines))


def lands_in_step7(directive, anchor, lines, bounds):
    """Whether apply-overlay puts this block inside Step 7: at the FIRST line equal to its anchor."""
    if bounds is None or directive not in ("before", "after"):
        return False
    try:
        at = lines.index(anchor)
    except ValueError:
        return False                        # an anchor that is not there: the block was not baked
    head, end = bounds
    if directive == "before":
        return head < at <= end             # before the heading is Step 6; before the end, Step 7
    return head <= at < end


def path_like(span):
    s = span.strip()
    if not s or any(c.isspace() for c in s) or s.startswith(("-", "$", "http", "/", "~")) or "://" in s:
        return False
    return "/" in s or EXT_RE.search(s) is not None


def registry(tree, files):
    """The Step 7 registry: {'file', 'state', 'entries': [{'line', 'documents', 'text'}]}."""
    reg = {"file": OVERLAY, "state": "none", "entries": []}
    if OVERLAY not in files:
        if OVERLAY in tree.not_read:
            reg["state"] = "not read"
        return reg
    if UPDATE_PROGRESS not in files:
        reg["state"] = "not located: %s is not tracked, so Step 7 cannot be found" % UPDATE_PROGRESS
        return reg
    delivered = split_lines(decode(files[UPDATE_PROGRESS]))
    bounds = step7_bounds(delivered)
    lines = split_lines(decode(files[OVERLAY]))
    in_reg, cur, fence, cands = False, None, None, []
    for n, line in enumerate(lines, 1):
        m = DIRECTIVE_RE.match(line)
        if m:
            cur, fence = None, None
            in_reg = lands_in_step7(m.group(1), m.group(2), delivered, bounds)
            continue
        if not in_reg:
            continue
        f = FENCE_RE.match(line)
        if fence:
            if closes(fence, f, line):
                fence = None
            continue
        if f:
            fence, cur = f.group(1), None    # a fenced item is an example, not an entry
            continue
        if ITEM_RE.match(line):
            cur = {"line": n, "parts": [line[ITEM_RE.match(line).end():].strip()]}
            cands.append(cur)
        elif cur is not None and line.strip() and line[:1] in (" ", "\t"):
            cur["parts"].append(line.strip())
        else:
            cur = None
    for e in cands:
        text = " ".join(" ".join(e.pop("parts")).split())
        spans = [s.strip() for s in SPAN_RE.findall(text)]
        if not spans or not (path_like(spans[0]) and tree.tracked(spans[0])):
            continue                        # an instruction or a note, not a registered document
        e["text"] = text
        e["documents"] = sorted(set(s for s in spans if path_like(s) and tree.tracked(s)))   # a glob never is
        reg["entries"].append(e)
    reg["state"] = "registered" if reg["entries"] else "none"
    return reg


# --- governing decisions ------------------------------------------------------------------------
def load_guard(top):
    """(decision-guard's module, None), or (None, why): compiled in memory from the copy the commit
    guard runs, so no bytecode is written next to it."""
    full = os.path.join(top, GD_CHECK)
    if not os.path.isfile(full):
        return None, "the declaration is tracked and its checker %s is not there" % GD_CHECK
    try:
        with open(full, "rb") as fh:
            code = compile(fh.read(), full, "exec", dont_inherit=True)
        mod = types.ModuleType("impact_preview_decision_guard")
        mod.__file__ = full
        exec(code, mod.__dict__)
    except (Exception, SystemExit) as exc:
        return None, "its checker %s does not load: %s: %s" % (GD_CHECK, type(exc).__name__,
                                                               " ".join(str(exc).split()))
    return mod, None


def decisions(tree, files, top):
    """{'state': 'absent'|'declared'|'not checked', 'reason', 'refuses', 'decisions': [...]}, the
    enforced decisions only, judged by decision-guard's own validate()."""
    def not_checked(reason, refuses=True):
        return {"state": "not checked", "reason": reason, "refuses": refuses, "decisions": []}

    if DECL not in tree.entries:
        return {"state": "absent", "decisions": []}
    if tree.entries[DECL][0] not in REGULAR:
        return not_checked("%s is a symbolic link or a submodule, which decision-guard does not read" % DECL)
    if DECL not in files:
        return not_checked("%s could not be read: %s" % (DECL, tree.not_read.get(DECL, "not read")))
    dg, why = load_guard(top)
    if dg is None:
        return not_checked(why)
    try:
        raw, err = dg.read_text(files[DECL])
        if err:
            return not_checked("%s %s" % (DECL, err[1]))
        decided, errors = dg.validate(raw)
        if errors or decided is None:
            errors = sorted(errors) or ["%s could not be read" % DECL]
            return not_checked("decision-guard rejects %s: %s%s" % (
                DECL, errors[0], " (and %d more)" % (len(errors) - 1) if len(errors) > 1 else ""))
        out = []
        for d in decided:
            if not d["_enforced"]:          # superseded: decision-guard does not check it
                continue
            eb, by = d["enforced_by"].strip(), None
            if not eb.startswith("none:"):
                p = dg.clean_path(eb)
                by = None if dg.bad_path(p) else p.rstrip("/")
            out.append({"id": d["id"], "live": [dg.glob_re(g) for g in d["live"]],
                        "exempt": [dg.glob_re(g) for g in d["exempt"]],
                        "homes": sorted(set(h["path"] for h in d["homes"])),
                        "pointers": sorted(set(d["pointers"])), "enforced_by": by})
    except Exception as exc:                # a checker this tool cannot use: its rows are unknown
        return not_checked("this tool cannot use %s: %s: %s" % (GD_CHECK, type(exc).__name__,
                                                                " ".join(str(exc).split())), False)
    return {"state": "declared", "decisions": out}


# --- the checks ---------------------------------------------------------------------------------
def checks_for(p, status, decl):
    out = []

    def add(key, effect=None):
        check, at, eff = EFFECT[key]
        out.append({"check": check, "at": at, "effect": effect or eff})

    if status in (DIRECTORY, NAME):
        return out                          # its tracked files carry their own checks
    if p == "progress.json":
        add("progress")
    if p.startswith("docs/") and status != "D":
        add("docs")
        if p.startswith("docs/architecture/") and IMAGE_RE.search(p):
            add("diagram")
    if p in ENTRY_DOCS:
        add("operations")
    if is_skill_file(p) and status != "D":
        add("naming")
    if p == DECL:
        add("decl")
    elif decl["state"] == "declared":
        enforced = decl["decisions"]
        live = sorted(d["id"] for d in enforced if any(r.fullmatch(p) for r in d["live"])
                      and not any(r.fullmatch(p) for r in d["exempt"]))
        homes = sorted(d["id"] for d in enforced if p in d["homes"])
        pointers = sorted(d["id"] for d in enforced if p in d["pointers"])
        enforcing = sorted(d["id"] for d in enforced if d["enforced_by"] == p)
        if live and status != "D":          # a deleted file holds no wording to refuse
            add("decl", "refuses the wording these decisions replaced, and a copy of a home's "
                        "sentences: %s" % ", ".join(live))
        if homes:
            add("decl", "a home of %s: refuses a copy of its sentences in a live file, and removing the "
                        "home or its heading" % ", ".join(homes))
        if pointers:
            add("decl", "a pointer of %s: refuses it when it names no home heading or is removed"
                % ", ".join(pointers))
        if enforcing:
            add("decl", ("the enforced_by of %s: refuses this removal" if status == "D" else
                         "the enforced_by of %s: refuses a commit that removes it") % ", ".join(enforcing))
    return out


# --- the preview --------------------------------------------------------------------------------
def worktree_status(top, tree, p):
    if p not in tree.entries:
        return "A"
    return "M" if os.path.lexists(os.path.join(top, p)) else "D"


def records(pairs):
    """[{'path', 'status', 'given'}], one per path, sorted by path."""
    return [{"path": p, "status": s, "given": []} for p, s in sorted(dict(pairs).items())]


def changed_paths(git, tree, args, cwd):
    """[{'path', 'status', 'given'}] sorted, and a label for the source. status is a git letter,
    DIRECTORY or NAME; given is the argument as typed, when it differs."""
    if args.staged:
        if git.run(["rev-parse", "-q", "--verify", "HEAD"], ok=(0, 1))[1] == 0:
            base = "HEAD"
        else:
            base, _ = git.text(["hash-object", "-t", "tree", "/dev/null"])
        out, _ = git.run(["diff", "--cached", "--name-status", "-z", "--no-renames", base])
        return records(name_status(out)), "--staged, read from the index"
    if args.diff is not None:
        if not args.diff or args.diff.startswith("-"):
            raise CannotRun("--diff %r: not a revision" % args.diff)
        _, rc = git.run(["rev-parse", "-q", "--verify", args.diff + "^{commit}"], ok=(0, 1, 128))
        if rc != 0:
            raise CannotRun("--diff %s: not a commit this repository has" % args.diff)
        out, _ = git.run(["diff", "--name-status", "-z", "--no-renames", args.diff, "--"])
        return records(name_status(out)), "--diff %s, read from the working tree" % args.diff
    top = os.path.realpath(git.cwd)
    here = os.path.realpath(cwd)            # -C through a symbolic link is the directory it names
    files, dirs, names = {}, {}, set()
    for raw in args.paths:
        rel = None
        if "://" not in raw:                # a URL is never a path, though it normalises to one
            full = os.path.normpath(os.path.join(here, raw))
            full = os.path.join(os.path.realpath(os.path.dirname(full)), os.path.basename(full))
            r = os.path.relpath(full, top).replace(os.sep, "/")
            if not (r == ".." or r.startswith("../") or os.path.isabs(r)):
                rel = r
        if rel is None:
            names.add(raw)                  # not a path in this work tree: a name, searched as text
            continue
        if rel in tree.entries:
            files.setdefault(rel, set()).add(raw)
            continue
        under = tree.under(rel)
        if under or os.path.isdir(full):
            if rel != ".":
                dirs.setdefault(rel, set()).add(raw)
            for p in under:
                files.setdefault(p, set())
            continue
        files.setdefault(rel, set()).add(raw)       # a path that is not tracked yet
    recs = [{"path": p, "status": worktree_status(top, tree, p), "given": sorted(g - {p})}
            for p, g in files.items()]
    recs += [{"path": d, "status": DIRECTORY, "given": sorted(g - {d})} for d, g in dirs.items()]
    recs += [{"path": n, "status": NAME, "given": []} for n in names]
    return sorted(recs, key=lambda r: (r["path"], r["status"])), "paths, read from the working tree"


def preview(args, cwd):
    git = locate(cwd, foreign=bool(args.checker_top))
    tree = Tree(git, args.staged)
    changed, source = changed_paths(git, tree, args, cwd)

    skills = [p for p in tree.paths if is_skill_file(p)]
    docs = [p for p in tree.paths if not is_skill_file(p) and document_kind(p)]
    tests = [p for p in tree.paths if not is_skill_file(p) and not document_kind(p) and is_test(p)]
    meta = [MANIFEST, DECL, OVERLAY, UPDATE_PROGRESS] + list(ENTRY_DOCS)
    files = tree.read(skills + docs + tests + meta)

    distributed = set()
    if MANIFEST in files:
        try:
            m = json.loads(files[MANIFEST].decode("utf-8-sig"))
            distributed = set(m.get("files") or {}) if isinstance(m, dict) else set()
        except (ValueError, UnicodeDecodeError, AttributeError, TypeError):
            distributed = set()
    skills = [p for p in skills if p not in distributed]
    docs = [p for p in docs if p not in distributed]
    tests = [p for p in tests if p not in distributed]
    texts = {p: Text(files[p]) for p in skills + docs + tests if p in files}
    readers = Readers(tests, texts)
    reg = registry(tree, files)
    decl = decisions(tree, files, os.path.realpath(args.checker_top) if args.checker_top else git.cwd)
    entry_rows = {e: operate_rows(decode(files[e])) for e in ENTRY_DOCS if e in files}

    out = []
    for c in changed:
        path, status = c["path"], c["status"]
        needles = needles_of(c)
        inside = path + "/" if status == DIRECTORY else None

        def own(f):
            """A file never names itself, nor a directory it is under."""
            return f == path or (inside is not None and f.startswith(inside))

        rec = {"path": path, "status": status, "names": [n for n, _ in needles],
               "distributed": path in distributed, "skills": [], "documents": [], "not_current": [],
               "tests": [], "operate": [], "registered": []}
        owner = skill_holding(path) if status != NAME else None
        for f in (x for x in skills if not own(x)):
            lines, by = search(texts[f], needles) if f in texts else ([], set())
            if f == owner:
                by.add("location")
            if by:
                rec["skills"].append(item(f, lines, by))
        for f in (x for x in docs if not own(x) and x in texts):
            lines, by = search(texts[f], needles)
            if by and document_kind(f) == "current":
                rec["documents"].append(item(f, lines, by))
            elif by:
                rec["not_current"].append(f)
        for f in (x for x in tests if not own(x)):
            lines, by = search(texts[f], needles) if f in texts else ([], set())
            if test_named_for(f, name_of(c)):
                by.add("test name")
            if by:
                rec["tests"].append(item(f, lines, by))
        cited = set(i["path"] for i in rec["tests"])
        found = [] if status in (DIRECTORY, NAME) else readers.of(path, lambda f: own(f) or f in cited)
        rec["folder_suites"] = {"count": len(found), "listed": found[:args.folder_cap],
                                "withheld": max(0, len(found) - args.folder_cap), "cap": args.folder_cap}
        for e in (x for x in sorted(entry_rows) if not own(x)):
            for n, label, line in entry_rows[e]:
                if any(x in line for x, _ in needles):
                    rec["operate"].append({"path": e, "line": n, "row": label})
        for e in reg["entries"]:
            if any(own(d) for d in e["documents"]) or any(x in e["text"] for x, _ in needles):
                rec["registered"].append({"line": e["line"], "documents": e["documents"]})
        rec["checks"] = checks_for(path, status, decl)
        rec["named"] = any(rec[k] for k in ("skills", "documents", "tests", "operate", "registered"))
        out.append(rec)

    groups = {}
    for rec in out:
        for c in rec["checks"]:
            groups.setdefault((c["check"], c["at"], c["effect"]), []).append(rec["path"])
    checks = [{"check": k[0], "at": k[1], "effect": k[2], "paths": sorted(v)}
              for k, v in sorted(groups.items())]
    notes = []
    if decl["state"] == "not checked":
        notes.append("decision-guard NOT CHECKED: %s; %s" % (
            decl["reason"], "the commit guard refuses every commit until that is fixed, and no "
            "decision row is listed" if decl["refuses"] else "no decision row is listed"))
    unnamed = sorted(set(r["path"] for r in out if not r["named"]))
    read = set(r["path"] for r in out if not r["named"] and r["folder_suites"]["count"])
    return {
        "tool": PROG, "source": source, "changed": out, "checks": checks, "notes": notes,
        "distributed": sorted(r["path"] for r in out if r["distributed"]),
        "registry": reg,
        "unnamed": {"count": len(unnamed), "of": len(out), "listed": unnamed[:args.cap],
                    "withheld": max(0, len(unnamed) - args.cap), "cap": args.cap,
                    "read_by_folder": len(read), "read_listed": sorted(read & set(unnamed[:args.cap]))},
        "not_read": [{"path": p, "reason": r} for p, r in sorted(tree.not_read.items())],
    }


# --- output -------------------------------------------------------------------------------------
def shown(p):
    return p if p.isprintable() else ascii(p)[1:-1]


def fmt_item(it):
    s = shown(it["path"])
    if it["lines"]:
        s += ":" + ",".join(str(n) for n in it["lines"])
        if it["more_lines"]:
            s += " (+%d more lines)" % it["more_lines"]
    extra = [w for w in ("test name", "location") if w in it["by"]]
    if extra:
        what = {"test name": "by its name", "location": "holds it"}
        s += " (%s%s)" % ("and " if it["lines"] else "", ", ".join(what[w] for w in extra))
    return s


def capped(paths, cap):
    shown_paths = ", ".join(shown(p) for p in paths[:cap])
    if len(paths) > cap:
        shown_paths += "%s(+%d more)" % (" " if cap else "", len(paths) - cap)
    return shown_paths


def plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def render(res):
    n_names = sum(1 for r in res["changed"] if r["status"] == NAME)
    n = len(res["changed"]) - n_names
    lines = ["%s: %s%s (%s)" % (PROG, plural(n, "changed path"),
                                ", %s searched as text" % plural(n_names, "name") if n_names else "",
                                res["source"])]
    cap = res["unnamed"]["cap"]
    for rec in res["changed"]:
        fs = rec["folder_suites"]
        if not rec["named"] and not fs["count"]:
            continue
        what = []
        if rec["status"] == NAME:
            what.append("a name, searched as text")
        elif rec["status"] == DIRECTORY:
            what.append("the directory; its tracked files are listed on their own")
        if len(rec["names"]) > 1:
            what.append("also searched: %s" % ", ".join(shown(x) for x in rec["names"][1:]))
        lines += ["", shown(rec["path"]) + ("  (%s)" % "; ".join(what) if what else "")]
        for key, label in (("skills", "skills and commands"), ("documents", "documents"),
                           ("tests", "tests")):
            if rec[key]:
                lines.append("  %s: %s" % (label, "; ".join(fmt_item(i) for i in rec[key])))
        if fs["count"]:
            head = "  suites that read its folder"
            if fs["withheld"]:
                head += " (%d of %d listed, %d withheld, --folder-cap %d)" % (
                    len(fs["listed"]), fs["count"], fs["withheld"], fs["cap"])
            if fs["listed"]:
                head += ": " + "; ".join("%s:%d (%s)" % (shown(i["path"]), i["line"], shown(i["via"]))
                                         for i in fs["listed"])
            lines.append(head)
        if rec["operate"]:
            lines.append("  operate and rebuild: %s" % "; ".join(
                "%s:%d (%s)" % (o["path"], o["line"], o["row"]) for o in rec["operate"]))
        if rec["registered"]:
            lines.append("  registered for /update-progress Step 7: %s" % "; ".join(
                "%s:%d%s" % (OVERLAY, r["line"], " (%s)" % ", ".join(r["documents"]) if r["documents"] else "")
                for r in rec["registered"]))
        if rec["not_current"]:
            k = len(rec["not_current"])
            lines.append("  not kept current, not listed: %d dated, archived or hand-off document%s"
                         % (k, "" if k == 1 else "s"))
    if res["checks"] or res["notes"]:
        lines += ["", "Checks that will look at these paths:"]
        for c in res["checks"]:
            at = "at commit" if c["at"] == AT_COMMIT else c["at"]
            lines.append("  %s, %s: %s: %s" % (c["check"], at, c["effect"], capped(c["paths"], cap)))
        lines += ["  " + x for x in res["notes"]]
    if res["distributed"]:
        lines += ["", "Delivered by the distribution (%s); the next distribution overwrites a change "
                      "to: %s" % (MANIFEST, capped(res["distributed"], cap))]
    reg = res["registry"]
    if reg["entries"]:
        lines += ["", "Registered for /update-progress Step 7 in %s; each is read when its condition "
                      "fits the change:" % OVERLAY]
        for e in reg["entries"]:
            t = e["text"] if len(e["text"]) <= 150 else e["text"][:147] + "..."
            lines.append("  line %d: %s" % (e["line"], t))
    elif reg["state"] not in ("none", "registered"):
        lines += ["", "Registered for /update-progress Step 7: %s" % reg["state"]]
    u = res["unnamed"]
    read = " (%d of them read by a folder's suites, above)" % u["read_by_folder"] if u["read_by_folder"] else ""
    lines += ["", "Nothing names %d of %d changed path%s%s%s; %d listed, %d withheld (--cap %d)%s"
              % (u["count"], u["of"], "" if u["of"] == 1 else "s", " and names" if n_names else "",
                 read, len(u["listed"]), u["withheld"], cap, ":" if u["listed"] else ".")]
    lines += ["  " + shown(p) + ("  (read by its folder's suites, above)" if p in u["read_listed"] else "")
              for p in u["listed"]]
    return "\n".join(lines) + "\n"


def write(stream, text):
    try:
        stream.write(text)
        stream.flush()
    except (BrokenPipeError, OSError):
        pass


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="impact_preview.py",
        description="Before the work: what else a change to these paths has to move. Advisory.")
    ap.add_argument("paths", nargs="*", help="the paths you are about to change, or names to search")
    ap.add_argument("--staged", action="store_true", help="what the index changes against HEAD")
    ap.add_argument("--diff", metavar="BASE", help="what the working tree changes against BASE")
    ap.add_argument("--json", action="store_true", help="one JSON object on stdout")
    ap.add_argument("-C", metavar="DIR", default=".", dest="cwd", help="run in DIR")
    ap.add_argument("--cap", type=int, default=CAP,
                    help="how many unnamed paths, and paths of a check, to list (default 20)")
    ap.add_argument("--folder-cap", type=int, default=FOLDER_CAP,
                    help="how many suites that read a path's folder to list (default 8)")
    ap.add_argument("--checker-top", metavar="DIR",
                    help="load decision-guard from DIR's copy, never from the checkout read (a run over "
                         "another repository then runs none of its files)")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    chosen = sum((bool(args.paths), args.staged, args.diff is not None))
    if chosen != 1:
        ap.error("give paths, --staged or --diff <base>: exactly one of them")
    if args.cap < 0 or args.folder_cap < 0:
        ap.error("--cap and --folder-cap must be 0 or more")
    try:
        res = preview(args, os.path.abspath(args.cwd))
    except CannotRun as exc:
        why = " ".join(str(exc).split())
        if args.json:
            write(sys.stdout, json.dumps({"tool": PROG, "error": why, "exit": 2}) + "\n")
        write(sys.stderr, "%s: cannot run: %s\n" % (PROG, why))
        return 2
    code = 2 if res["not_read"] else 0
    if args.json:
        res["exit"] = code
        write(sys.stdout, json.dumps(res, sort_keys=True, ensure_ascii=False) + "\n")
    else:
        write(sys.stdout, render(res))
    for nr in res["not_read"]:
        write(sys.stderr, "%s: cannot read %s: %s\n" % (PROG, shown(nr["path"]), nr["reason"]))
    if code:
        write(sys.stderr, "%s: NOT COMPLETE: %d file%s could not be read; what was read is listed\n"
              % (PROG, len(res["not_read"]), "" if len(res["not_read"]) == 1 else "s"))
    return code


def run(argv=None):
    """main(), with a defect anywhere as exit 2 in one line, never Python's exit 1."""
    try:
        return main(argv)
    except SystemExit:
        raise
    except Exception as exc:
        write(sys.stderr, "%s: cannot run: %s: %s\n" % (PROG, type(exc).__name__,
                                                       " ".join(str(exc).split())))
        return 2


if __name__ == "__main__":
    sys.exit(run())
