---
name: syndicate-web-extension-scenario
description: Write a scenario that the Claude in Chrome extension follows step by step to show what a project's web interface does, while the operator records the screen with Game Bar - in the language the request names (otherwise the request's own language), labels exactly as the code renders them, rehearsed by navigation only where sign-in allows, with no secret or protected text, and the recording's folder and file name prepared outside git. Use when the operator asks for a demonstration, walkthrough, recorded tour or scenario of a web interface for the web extension, Claude in Chrome or a recording.
---

# Web extension scenario

Read `.claude/skills/syndicate-web-extension-scenario/SKILL.md` completely and follow it: it is the
procedure, and this file only points to it.

In short: settle what to show and the exact real actions from the request; read labels, order and
selectors from the code; write one `docs/handoff/<YYYY-MM-DD>-<name>/scenario.md` addressed to the
extension (Before you start, numbered steps, If something goes wrong, Notes for the extension);
check it against the code and rehearse every step that sends nothing in a headless browser that
refuses all but GET and sign-in, never automating a real sign-in; name the recording folder
`%USERPROFILE%\Videos\Captures\<project>\` and file outside git; commit and report. Never drive the
operator's browser, never send anything to the live interface while preparing, and never commit a
video. Do not restate the procedure in Codex prose; the canonical file is the only text.
