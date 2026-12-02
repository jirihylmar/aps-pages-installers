---
name: syndicate-web-extension-scenario
description: Write a scenario that the Claude in Chrome extension follows step by step to show what a project's web interface does, while the operator records the screen with Game Bar. The scenario is written in the language the request names (otherwise in the request's own language). It quotes the page's labels exactly as the code renders them, is rehearsed by navigation only where the sign-in allows, and carries no secret and no text the project may not copy. It also prepares the recording's folder and file name outside git. Invoke when the operator asks for a demonstration, a walkthrough, a recorded tour or a scenario of a web interface "for the web extension", "for Claude in Chrome" or "to record", and before changing a scenario written by it.
---

# syndicate-web-extension-scenario

The operator shows what a project's web interface does by handing a browser tab to the **Claude in
Chrome extension** (the extension). The extension follows a written scenario, and the operator
records the screen with **Game Bar**. This skill writes that scenario. The video is the record of the
demonstration: the skill writes no work record beside the scenario, and no video enters git.

The session **only writes**. It never drives the operator's browser or the extension, and it never
sends anything to the live interface while it prepares (no question, no form, no click that changes
state). Every real action belongs to the extension during the recording.

It applies to any project that serves a web interface. A project without one has nothing to show this
way.

Generalized from mitt-sparks-gateway's dated hand-off of 2026-11-16 (a Czech demonstration scenario,
its navigation-only rehearsal, and the five errors that rehearsal found). Agreed with the operator on
2026-12-02, in the engine's session.

## 1. Settle the request

Take these from the operator's request. Ask only about what it leaves open, in one round
(`PROJECT_CHARTER.md` § 3 *Putting a decision to the operator*):

| What | Default when the request does not say |
|---|---|
| **What to show, in what order.** The request's own order is the scenario's order. | none: ask |
| **The real actions.** Each one exact: what is typed or chosen, which option is picked. Anything that costs (a model call, a paid API, a message to a person, a write to data) is named with its cost. | only what the request names; nothing else is sent |
| **The language of the scenario.** | the language the request names; otherwise the language the request is written in |
| **The language of the page.** | the scenario's language, if the interface offers it. Step 1 of the scenario switches the page to it. |
| **The address**, and how the operator opens it: local forward, public address (`/public-addresses`), a token or a window that only the operator holds | the address in the project's README `## Addresses` table |
| **The sign-in.** Who the demonstration signs in as, and whether the operator signs in before handing over the tab | the operator signs in, then hands over the tab |
| **Time limits.** A window that ends, a quota, how long the real actions take | measured from the project's own records, never guessed (§ 4) |
| **What the project's rules forbid copying** (release text, personal data, customer data, ground truth) | read the project's CLAUDE.md and access rules; when unsure, ask |

If showing a page would send protected text to Anthropic through the extension (the extension reads
pages as text or screenshots), or would put it in a video, that is the operator's decision **before**
the recording. Put it to them, and record the answer in the scenario's *Before you start* section. The
fallback is that the operator clicks those steps themselves with the extension switched off for the tab.

## 2. Read the interface from the code, not from memory

- **Labels and headings** come from the templates and the string tables, in the page language of the
  run. Quote them character for character, non-breaking spaces and typographic quotes included. Where
  part of a label varies (a time, a count, an inflected word), quote the fixed part and write `…` for
  the rest.
- **Order and behaviour** come from the routes and the client scripts: what reloads the page, what opens
  in a new tab, what refreshes itself, what a click submits at once.
- **Selectors** come from the project's own browser tests when it has them; otherwise from the
  templates. They go in the last section of the scenario, for checking only.
- **What a real action produces** (states a panel goes through, how it ends, how long it takes)
  comes from the code and from earlier runs that the project recorded. Give each duration as a usual
  range, with the source behind it, and give the time after which the extension stops waiting.

## 3. Write the scenario

One file in the scenario's language: `docs/handoff/<YYYY-MM-DD>-<name>/scenario.md` (in another
language, use that language's word for scenario as the file name). The first line under the title is
the record line, written in that language:

```markdown
<!-- Dated record, hand-off, YYYY-MM-DD: not kept current. -->
> Dated hand-off of <date> for <the demonstration>. Not updated after that.
```

Address the scenario to the extension (*"you, the Claude in Chrome extension"*). Its sections, in
this order:

**Before you start**
- *What it is for*, in two sentences: what is shown, in what order, and that the operator is recording.
- *The address.* Which page the operator has open when they hand over the tab, and the common start of
  every path the steps use. A token, a password or a code is never in the file: the operator opens a
  tokened address or signs in themselves, and the scenario says *never read, copy, type or write it*.
- *Time.* When a window ends, how long the whole demonstration takes, and the latest time to start it.
- *What runs.* Each model, service or person the real actions reach, in one line each.
- *What to avoid.* Only the real actions in the steps, each sent once. No other choice from a list, no
  resend, no sign-out, no "new" or "reset" control, no reload while something is working. Stop after
  the last step.
- *How to move.* No pauses beyond waiting for a page (its main heading is visible) or for work to
  finish. *Go through* means scrolling top to bottom in steps of about three quarters of the screen,
  one after another, so that the video shows it. Click visible elements, so that the click shows on the
  video. The selectors at the end are for checking only. Quoted page text is exact, and `…` stands for
  the part that varies.
- *Decisions already taken*, such as the operator allowing the extension to read a page, with the date.
- *Recording.* The operator starts Game Bar (`Win+Alt+R`) on the browser window before step 1 and stops
  it after the last step. Game Bar records the window that was active when it started, so every step
  stays in that one browser window: a new tab is fine, a new window is not. The capture lands in
  Game Bar's captures folder (by default `%USERPROFILE%\Videos\Captures`). Name the folder and the
  file it is moved to (§ 5).

**Steps**, numbered without a break across short sections in the request's order. Each step starts
with a bold title of two or three words and says:
- what to click or type (the visible label, in quotes);
- what to wait for (a heading, a line, the end state of each panel);
- what to go through, naming the page's sections in order so that the extension misses none.

A real action states the exact text or choice, says it is sent once, and gives the usual duration and
when a run counts as finished. The last step says: stop, change nothing, and tell the operator in one
sentence how each real action ended, using only the names of the outcomes the page shows, never
figures or answers taken from it.

**If something goes wrong.** One bullet for each failure the code shows: a page that does not load
(wait at most a minute, reload once, then stop), an expired window or sign-in, work that does not finish
within the limit, a real action ending in something other than an answer (that is a result too: do not
repeat it), an expected choice that is not offered (the one fallback, and never another choice), a link
that does not open where expected. The fallback is always "stop and tell the operator" when nothing
safer exists.

**Notes for the extension.** Selectors for every element a step clicks or checks, and how parts of the
page that refresh themselves behave (look elements up again, because old references no longer hold).

What never enters the file: a token, password, code or key; the address of a token; text the
project's rules forbid copying (name it by its identifier, its topic, its position and at most four
opening words, and never quote it whole); answers, data, ground truth or personal data from the live
interface. Words the operator wrote in the request stay as written.

## 4. Check it: against the code, then a navigation-only rehearsal

1. **Against the code.** Compare every quoted label with the string tables and templates, character for
   character, and every path with the routes.
2. **Rehearse what sends nothing.** Use a headless browser (the project's own browser test kit when it
   has one, otherwise Playwright) at the window size of a laptop (for example 1366 × 768). Let it refuse
   every request except `GET` and the sign-in itself, and count the refused ones: the count must be
   zero. Walk the steps as the extension would: each heading, label, section order and selector, that
   the page scrolls to the end, that what should open in a new tab does, and that a fragment link lands
   where the step says. Real actions are not rehearsed: confirm only that their controls exist, and
   leave the fields empty.
3. **Sign-in is the usual limit.** Never automate a real sign-in with the operator's credentials (Google,
   an emailed code, a password, two-factor, central access), and never take a token or a cookie from the
   operator's browser. Rehearse what is reachable without it, or through the project's own test or
   simulated sign-in where one exists, at the address and with the access the project's rules allow.
   Steps behind a sign-in that cannot be rehearsed are named as not rehearsed.
4. **Fix the scenario from what the rehearsal found**, and run it again until it passes.
5. **Note it in the scenario**, as one line at the end of *Before you start*: which commit the labels
   were checked against, the date of the rehearsal, which steps it covered and which it did not (real
   actions, steps behind a sign-in). The rehearsal's screenshots and output stay outside git. They are
   never taken of a page with protected text, answers or ground truth.

The rehearsal never touches the live session the operator will record. When it can only reach the
interface through the same server, it signs in as a separate simulated user, or it does not run.

## 5. Prepare the recording path, outside git

A video is too large for git and is never committed. The scenario names where it goes:

- **Folder:** `%USERPROFILE%\Videos\Captures\<project>\` on the machine where the operator records.
- **File:** `<YYYY-MM-DD>-<name>.mp4`, the same date and name as the scenario's folder.

When this session runs on that machine (WSL, with the Windows home under `/mnt/c/Users/<name>/`),
create the folder (it holds nothing else). Otherwise name it in the scenario and in the report. The
last step reminds the operator to stop Game Bar and move the capture to that folder under that name.
Nothing about the video is written to the repository except its folder and file name in the scenario.

## 6. Hand it over

Commit the scenario (the commit guard runs docs-check on it) and push. In the report give:
- the scenario's path and commit, and a link to it on the origin;
- the recording folder and file name;
- how to start: open the address and sign in if needed, start Game Bar on that window, open the
  extension's side panel in that tab, and give it the scenario (paste its text, or attach the file)
  with *"Follow this scenario exactly."*;
- what the rehearsal did not cover, and any decision still open from § 1.

## Never

- Never drive the operator's browser or the extension, and never send anything to the live interface
  while preparing.
- Never put a secret, a tokened address, protected text, live answers or data in the scenario.
- Never commit a video, a screenshot of a protected page, or rehearsal output.
- Never automate a real sign-in or reuse the operator's session to rehearse.
- Never add steps, questions or choices that the request does not contain. A fallback replaces one
  that fails; it does not add another.
