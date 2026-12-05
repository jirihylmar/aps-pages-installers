---
name: syndicate-web-extension-scenario
description: Write a scenario that the Claude in Chrome extension follows step by step to show what a project's web interface does, while the operator records the screen with Game Bar - in the language the request names (otherwise the request's own language), labels exactly as the code renders them, rehearsed by navigation only where sign-in allows, with no secret or protected text, and the recording's folder and file name prepared outside git; wireframes of each screen on request; a take run by the session only when the operator asks. Use when the operator asks for a demonstration, walkthrough, recorded tour or scenario of a web interface for the web extension, Claude in Chrome or a recording.
---

# Web extension scenario

Read `.claude/skills/syndicate-web-extension-scenario/SKILL.md` completely and follow it: it is the
procedure, and this file only points to it.

In short: settle what to show and the exact real actions from the request; read labels, order and
selectors from the code; write one `docs/handoff/<YYYY-MM-DD>-<name>/scenario.md` addressed to the
extension (Before you start, numbered steps, If something goes wrong, Notes for the extension);
check it against the code and rehearse every step that sends nothing in a headless browser that
refuses all but GET and sign-in, never automating a real sign-in (where sign-in blocks it, the first
take is the rehearsal); when the request asks, draw one SVG wireframe per screen from the code and check
the folder with `wireframe_check.py` (a copy with the real content only on the operator's word, beside
the video, never in git, drawn with `real_content_extract.js` and `real_content.py`); name the recording folder
`%USERPROFILE%\Videos\Captures\<project>\` and file (`-take2` for a later take) outside git; commit and
report. While preparing, never drive the operator's browser and never send anything to the live
interface; run a recorded take only when the operator asks (§ 8). Never commit a video. Do not restate the procedure in Codex prose; the canonical file is the only text.
