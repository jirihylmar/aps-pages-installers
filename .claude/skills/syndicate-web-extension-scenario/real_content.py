#!/usr/bin/env python3
"""real_content.py - draw the copy of the wireframes WITH THE REAL CONTENT (SKILL.md § 6), from the
page data real_content_extract.js collected in the browser. The drawings go into the project's hand-off folder
(SKILL.md § 6); the page data stays beside the video, never in git.

usage: real_content.py PLAN.json DATA.json OUT_DIR

DATA.json: {"<page>": <what __ex(...) returned, parsed>, ...}, one download from the browser.
PLAN.json:
  {"date": "YYYY-MM-DD", "demo": "<the demonstration>", "footer": "<one line under each drawing>",
   "steps": {"6": "<step 6's bold title>", ...},
   "screens": [{"page": "<page>", "file": "06-overview", "title": "<screen>",
                "from": 0 | "<anchor>.top" | "<anchor>.bottom", "to": "H" | "vh" | <number> | "<anchor>.top|bottom",
                "fixed": "keep" | "drop" | "cover",   # fixed bars: keep, leave out, or hide what they cover
                "cells": false}]}                     # true: clip text to fixed-height scrolling cells
Each screen is cut into parts (-1, -2, ...) that fit 1350 x 1600; run wireframe_check.py on OUT_DIR after.

What it corrects, each found in a real take (2026-12-05, mitt-sparks-gateway and mitt-sparks-monitor):
the content of a closed <details> still has layout boxes in the DOM; a label repeated by its parent;
a pill on its own line above a value; fixed-height cells that scroll; a fixed input bar over content;
translucent dark fills read without their alpha (drawn light); text in a narrower page font (fitted
with textLength, never cut).
"""
import json, sys, html, math, re, os

ACCENT = "#c2410c"
MAXH = 1540


def esc(s):
    return html.escape(s, quote=True)


def wrap(text, chars, lines):
    words, out, cur = text.split(" "), [], ""
    for w in words:
        while len(w) > chars:
            if cur:
                out.append(cur); cur = ""
            out.append(w[:chars]); w = w[chars:]
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= chars:
            cur += " " + w
        else:
            out.append(cur); cur = w
    if cur:
        out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = (out[-1][: max(1, chars - 1)]).rstrip() + "…"
    return out


def render(data, prefix, title, y0, y1, drop_fixed=False, maxw=1280, xpad=16, record=None, steps=None, footer="", demo="", date=""):
    items = [i for i in data["items"] if i[2] + i[4] > y0 and i[2] < y1 and not (drop_fixed and i[-1])]
    W = data["W"]
    narrow = [i for i in items if i[3] < 0.9 * W]
    xmin = max(0, min(i[1] for i in narrow) - xpad) if narrow else 0
    xmax = min(W, max(i[1] + i[3] for i in narrow) + xpad) if narrow else W
    k = min(1.0, maxw / (xmax - xmin))
    marks = [m for m in data.get("marks", []) if y0 <= m[2] < y1]
    legend_h = 40 + 24 * len({str(m[0]) for m in marks}) if marks else 0
    part_css = (MAXH - legend_h - 30) / k
    nparts = max(1, math.ceil((y1 - y0) / part_css))
    files = []
    for p in range(nparts):
        a = y0 + p * part_css
        b = min(y1, a + part_css)
        pitems = [i for i in items if a <= i[2] < b or (i[2] < a and i[2] + i[4] > a and i[0] == "b")]
        pmarks = [m for m in marks if a <= m[2] < b]
        width = math.ceil((xmax - xmin) * k)
        body_h = math.ceil((b - a) * k) + 10
        lh_ = 40 + 24 * len({str(m[0]) for m in pmarks}) if pmarks else 0
        height = body_h + lh_ + 26
        X = lambda x: round((x - xmin) * k, 1)
        Y = lambda y: round((y - a) * k, 1)
        o = [f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>']
        for i in pitems:
            if i[0] == "b":
                _, x, y, w, h, bg, bc, rad, tag, _f = i
                lum = lambda c: (0.3*int(c[1:3],16)+0.59*int(c[3:5],16)+0.11*int(c[5:7],16)) if c and len(c) == 7 else 255
                if lum(bg) < 40: bg = "#f1f5f9"   # a translucent dark fill, read without its alpha
                if lum(bc) < 40: bc = "#d1d5db"
                if not bg and not bc:
                    if tag in ("SECTION", "NAV", "HEADER", "TR", "FORM", "ASIDE", "ARTICLE", "DETAILS"):
                        continue
                    bc = "#d1d5db"
                yy, hh = max(y, a), min(y + h, b) - max(y, a)
                if hh <= 0:
                    continue
                o.append(f'<rect x="{X(x)}" y="{Y(yy)}" width="{round(w*k,1)}" height="{round(hh*k,1)}" rx="{round(rad*k,1)}" '
                         f'fill="{bg or "none"}" stroke="{bc or "none"}" stroke-width="1"/>')
        texts = [i for i in pitems if i[0] == "t"]
        for i in pitems:
            if i[0] != "t":
                continue
            _, x, y, w, h, fs, fw, c, lh, text, align, _f = i
            single = h < 1.6 * lh
            # the next thing on the same line tells where this text really ends
            nxt = [j[1] for j in texts if j is not i and abs(j[2] - y) < lh * 0.6 and x + 30 < j[1] < x + w]
            room = (min(nxt) - x - 6) if (single and nxt) else (w if single else None)
            # a pill that repeats the start of the text it sits on is not drawn again
            if single and w < 220 and any(j is not i and abs(j[1] - x) < 12 and abs(j[2] - y) < lh and j[3] > w + 40
                                          and j[9].lower().startswith(text.lower()) for j in texts):
                continue
            ph = text.startswith("\u0001")
            text = text.lstrip("\u0001")
            fsz = fs * k
            chars = max(4, int(w / (fs * 0.5)))
            nl = max(1, round(h / lh)) if h >= lh * 0.6 else 1
            nl = min(nl, max(1, int((b - y) / lh)))
            lines = wrap(text, chars, nl)
            anchor, tx = ("middle", X(x + w / 2)) if align == "center" else (("end", X(x + w)) if align in ("right", "end") else ("start", X(x)))
            fill = "#9ca3af" if ph else c
            if room is not None and anchor == "start":
                lines = [text]
            for n, line in enumerate(lines):
                ty = Y(y + n * lh + (lh - fs) / 2 + fs * 0.82)
                tl = ""
                if room is not None and anchor == "start" and len(line) * fs * (0.56 if fw else 0.5) > room:
                    tl = f' textLength="{round(room*k,1)}" lengthAdjust="spacingAndGlyphs"'
                o.append(f'<text x="{tx}" y="{ty}" font-size="{round(fsz,1)}" fill="{fill}" font-weight="{"bold" if fw else "normal"}" '
                         f'text-anchor="{anchor}"{tl}>{esc(line)}</text>')
        for m in pmarks:
            n, x, y, w, h = m
            cx = min(X(x + w) + 14, width - 14)
            cy = Y(y) + min(h * k / 2, 14)
            r = 12 if len(str(n)) <= 2 else 16
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ACCENT}"/>')
            o.append(f'<text x="{cx}" y="{cy+4.5}" font-size="12" fill="#ffffff" font-weight="bold" text-anchor="middle">{esc(str(n))}</text>')
        ly = body_h + 10
        o.append(f'<line x1="0" y1="{ly}" x2="{width}" y2="{ly}" stroke="#e5e7eb" stroke-width="1"/>')
        if pmarks:
            o.append(f'<text x="16" y="{ly+28}" font-size="15" fill="#1f2937" font-weight="bold" text-anchor="start">Kroky</text>')
            for j, key in enumerate(sorted({str(m[0]) for m in pmarks}, key=lambda s: int(re.split(r"\D", s)[0]))):
                yy = ly + 52 + 24 * j
                o.append(f'<circle cx="30" cy="{yy-5}" r="12" fill="{ACCENT}"/>')
                o.append(f'<text x="30" y="{yy}" font-size="12" fill="#ffffff" font-weight="bold" text-anchor="middle">{esc(key)}</text>')
                names = " · ".join((steps or {}).get(s, "") for s in re.findall(r"\d+", key))
                o.append(f'<text x="52" y="{yy}" font-size="14" fill="#1f2937" font-weight="normal" text-anchor="start">{esc(names)}</text>')
        o.append(f'<text x="16" y="{height-8}" font-size="12" fill="#6b7280" font-weight="normal" text-anchor="start">'
                 f'{esc(footer)}</text>')
        suffix = "" if nparts == 1 else "-" + str(p + 1)
        name = f"{prefix}{suffix}.svg"
        t = title + ("" if nparts == 1 else f" ({p+1}/{nparts})")
        rec = record or f"wireframe of {t} for {demo}, drawn from the page during the take of {date}, with its real content and only secrets hidden"
        svg = (f"<!-- Dated record, hand-off, {date}: {esc(rec)}. Not kept current. -->\n"
               f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="Helvetica, Arial, sans-serif">\n'
               f"<title>{esc(t)}</title>\n" + "\n".join(o) + "\n</svg>\n")
        open(name, "w", encoding="utf-8").write(svg)
        files.append((name, width, height))
    return files


def drop_closed(data):
    it = data["items"]; drop = set()
    for i, d in enumerate(it):
        if not (d[0] == "b" and d[8] == "DETAILS"): continue
        B = d[2] + d[4]
        j = i + 1
        while j < len(it) and it[j][2] < B - 2: j += 1   # the summary
        start, ymax, k = j, B, j
        while k < len(it):
            y = it[k][2]
            if y < ymax - 2 and y <= B + 80: break       # jumped back: hidden run ended
            ymax = max(ymax, y); k += 1
        else:
            continue
        if k > start and ymax > B + 5: drop.update(range(start, k))
    d2 = dict(data); d2["items"] = [x for n, x in enumerate(it) if n not in drop]
    return d2

def pill_lines(data):
    it = [list(i) for i in data["items"]]
    for n, a in enumerate(it):
        if a[0] != "t" or a[4] < 1.8 * a[8]: continue
        for m in range(n + 1, min(n + 4, len(it))):
            b = it[m]
            if b[0] == "b" and b[5] and abs(b[1] - a[1]) < 10 and abs(b[2] - a[2]) < 6 and b[3] < a[3] * 0.6:
                pt = it[m + 1][9] if m + 1 < len(it) and it[m + 1][0] == "t" else ""
                if pt and not a[9].lower().startswith(pt.lower()):
                    d = b[4] + 4; a[2] += d; a[4] -= d
                break
    d = dict(data); d["items"] = it; return d

def dedup_text(data):
    it = data["items"]; drop = set()
    for n, a in enumerate(it):
        if a[0] != "t" or a[4] > 2 * a[8]: continue
        for b in it[n+1:n+8]:
            if b[0] == "t" and b[9] and b[9] in a[9] and a[1] - 2 <= b[1] and b[1] + b[3] <= a[1] + a[3] + 2 and abs(b[2] - a[2]) < a[8]:
                drop.add(n); break
    d = dict(data); d["items"] = [x for n, x in enumerate(it) if n not in drop]; return d

def under_fixed(data):
    low = [i[2] for i in data["items"] if i[-1] and i[2] > data["vh"] / 2]
    if not low: return data
    fy = min(low)
    d = dict(data); d["items"] = [i for i in data["items"] if i[-1] or i[2] + min(i[4], 30) < fy]; return d

def clip_cells(data):
    # a result cell has a fixed height and scrolls: drop what lies below the cell it belongs to
    out, cur = [], None
    for i in data["items"]:
        if i[0] == "b" and i[8] == "ARTICLE": cur = None
        if i[0] == "b" and i[8] == "DIV" and i[6]:
            cur = i; out.append(i); continue
        if cur and cur[1] - 2 <= i[1] and i[2] >= cur[2] + cur[4] - 4:
            continue
        if cur and cur[1] - 2 <= i[1] < cur[1] + cur[3] and i[2] + i[4] > cur[2] + cur[4]:
            i = list(i); i[4] = cur[2] + cur[4] - i[2] - 4
        out.append(i)
    d = dict(data); d["items"] = out; return d


def resolve(v, d):
    if isinstance(v, (int, float)): return float(v)
    if v == "H": return float(d["H"])
    if v == "vh": return float(d["vh"])
    name, end = v.rsplit(".", 1)
    return float(d["an"][name][0 if end == "top" else 1])


def main():
    plan, data, out = sys.argv[1:4]
    plan = json.load(open(plan, encoding="utf-8")); data = json.load(open(data, encoding="utf-8"))
    os.makedirs(out, exist_ok=True); os.chdir(out)
    for sc in plan["screens"]:
        d = dedup_text(drop_closed(data[sc["page"]]))
        d = pill_lines(d)
        if sc.get("cells"): d = clip_cells(d)
        if sc.get("fixed") == "cover": d = under_fixed(d)
        y0 = resolve(sc.get("from", 0), d); y1 = resolve(sc.get("to", "H"), d)
        for f in render(d, sc["file"], sc["title"], y0, y1, drop_fixed=sc.get("fixed") == "drop",
                        steps=plan.get("steps", {}), footer=plan.get("footer", ""), demo=plan["demo"], date=plan["date"]):
            print(*f)


if __name__ == "__main__":
    main()
