#!/usr/bin/env python3
"""wireframe_check.py - check the wireframes a scenario's hand-off carries (SKILL.md § 6).

Usage: wireframe_check.py <folder> [<folder>...]

Every *.svg in each folder must:
  - parse as XML with an <svg> root;
  - carry no script, image, foreignObject, and no reference outside itself (an href or xlink:href
    that is not a local #fragment, a url(...) that is not url(#...), an @import);
  - start with the record line as a comment ("Dated record, hand-off, YYYY-MM-DD: wireframe of ...");
  - carry a <title>;
  - have a viewBox no larger than 1350 x 1600 (the docs-check limit for a diagram).

Read-only. Exit 0 when every file passes, 1 with each finding named, 2 when a folder is missing or
holds no SVG. Never opens anything but the files it checks.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

MAX_W, MAX_H = 1350, 1600
SVG_NS = "{http://www.w3.org/2000/svg}"
FORBIDDEN = {"script", "image", "foreignObject", "iframe", "object", "embed", "audio", "video"}
RECORD = re.compile(r"<!--\s*Dated record, hand-off, \d{4}-\d{2}-\d{2}: wireframe of .+?-->", re.S)
EXTERNAL_URL = re.compile(r"url\(\s*['\"]?(?!#)", re.I)


def local(tag):
    return tag.split("}", 1)[1] if tag.startswith("{") else tag


def check(path):
    found = []
    text = path.read_text(encoding="utf-8", errors="replace")
    head = text.lstrip()
    if head.startswith("<?xml"):
        head = head.split("?>", 1)[1].lstrip() if "?>" in head else head
    if not RECORD.match(head):
        found.append("no record line as its first comment ('Dated record, hand-off, YYYY-MM-DD: wireframe of ...')")
    if "<!DOCTYPE" in text or "<!ENTITY" in text:
        found.append("a DOCTYPE or entity declaration")
        return found
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return found + ["does not parse: %s" % e]
    if local(root.tag) != "svg":
        return found + ["root element is <%s>, not <svg>" % local(root.tag)]
    vb = root.get("viewBox")
    if not vb:
        found.append("no viewBox")
    else:
        try:
            _, _, w, h = (float(x) for x in vb.replace(",", " ").split())
            if w > MAX_W or h > MAX_H:
                found.append("viewBox %gx%g is over %dx%d" % (w, h, MAX_W, MAX_H))
        except ValueError:
            found.append("viewBox %r is not four numbers" % vb)
    if not any(local(el.tag) == "title" and (el.text or "").strip() for el in root.iter()):
        found.append("no <title>")
    for el in root.iter():
        name = local(el.tag)
        if name in FORBIDDEN:
            found.append("a <%s> element" % name)
        for k, v in el.attrib.items():
            key = local(k)
            if key == "href" and not v.startswith("#"):
                found.append("a reference outside the file (%s=%r on <%s>)" % (key, v, name))
            elif key.lower().startswith("on"):
                found.append("an event handler (%s on <%s>)" % (key, name))
            elif EXTERNAL_URL.search(v):
                found.append("an external url() in %s on <%s>" % (key, name))
        if name == "style" and el.text and ("@import" in el.text or EXTERNAL_URL.search(el.text)):
            found.append("an external reference in <style>")
    return found


def main(argv):
    if not argv:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    bad = 0
    for folder in argv:
        d = Path(folder)
        files = sorted(d.glob("*.svg")) if d.is_dir() else []
        if not files:
            print("NOT CHECKED %s: no folder or no .svg in it" % folder)
            return 2
        for f in files:
            found = check(f)
            if found:
                bad += 1
                for x in found:
                    print("REFUSED %s: %s" % (f, x))
            else:
                print("ok %s" % f)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
