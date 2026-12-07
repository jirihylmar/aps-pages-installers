---
name: syndicate-web-extension-scenario
description: Write a scenario that the Claude in Chrome extension follows step by step to show what a project's web interface does, while the operator records the screen with Game Bar. The scenario is written in the language the request names (otherwise in the request's own language). It quotes the page's labels exactly as the code renders them, is rehearsed by navigation only where the sign-in allows, and carries no secret and no text the project may not copy. It also prepares the recording's folder and file name outside git, draws wireframes of each screen when the request asks for them (base images for delivery documentation), and runs a recorded take itself only when the operator asks. Invoke when the operator asks for a demonstration, a walkthrough, a recorded tour or a scenario of a web interface "for the web extension", "for Claude in Chrome" or "to record", and before changing a scenario written by it.
---

# syndicate-web-extension-scenario

The operator shows what a project's web interface does by handing a browser tab to the **Claude in
Chrome extension** (the extension). The extension follows a written scenario, and the operator
records the screen with **Game Bar**. This skill writes that scenario. The video is the record of the
demonstration: the skill writes no work record beside the scenario, and no video enters git.

While it prepares, the session **only writes**. It does not drive the operator's browser or the
extension, and it sends nothing to the live interface (no question, no form, no click that changes
state). Every real action belongs to the recorded take. The extension runs the take, or the session
does when the operator asks it to (§ 8).

**Takes run on the workstation.** Every recorded take runs in the Chrome of the operator's workstation,
where the operator records and keeps the recordings, never in a browser on a host: a host's browser is
not always there, and the sign-ins (an e-mailed code, Google, central access) are the operator's, in
the operator's browser. The project's session may write the scenario on any host; the take is run on
the workstation, by the extension or by a session there (§ 8), which reads the scenario from the
project's origin or, when that cannot be reached, from the project's checkout, naming its commit. The
operator, 2026-12-07: *"we always run here, on the local as browser on hosts is not always available,
signins eg."*

It applies to any project that serves a web interface. A project without one has nothing to show this
way.

Generalized from mitt-sparks-gateway's dated hand-off of 2026-11-16 (a Czech demonstration scenario,
its navigation-only rehearsal, and the five errors that rehearsal found). Agreed with the operator on
2026-12-02, in the engine's session. Changed on 2026-12-03 from its first recorded use, in
app-brm-manufacturing-products: a take the session runs (§ 8), the first take as the rehearsal where
the sign-in blocks one (§ 4), restored fields, numbered takes, scrolling by script. Wireframes (§ 6)
were added on the operator's word the same day.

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
| **Wireframes** of the screens the steps show, as base images for delivery documentation (§ 6) | none: drawn only when the request asks for them |
| **Who runs the take**: the extension, or a session on the workstation through the Claude in Chrome tools (§ 8); always in the workstation's Chrome | the extension; a session only when the operator asks it to |

**The take's own copies are the operator's, and no rule stops them.** The operator is the principal
developer, and the workstation is trusted. So the video, the real-content wireframes and the page data
may hold whatever the page showed, protected text included. They may sit on the workstation and in the
private store (§ 5), whatever a project's rule says about copies off its host. Nothing is asked or amended
for them, before the take or after it. What stays forbidden is git, which keeps protected text as its
identifier only (§ 6), and handing a copy to anyone else. The operator, 2026-12-07: *"by principe, i am
the principal developer, this computer is tructed. no issue there, dont complicate it"*. This came after
mitt-sparks-gateway's access_rule:35.13 had needed an amendment (hrm-424a77c3) for one take's copies.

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
  the part that varies. Stay about 5 seconds on a page or document that fits on one screen, so that the
  video shows it.
- *Decisions already taken*, such as the operator allowing the extension to read a page, with the date.
- *Recording.* The operator starts Game Bar (`Win+Alt+R`) on the browser window before step 1 and stops
  it after the last step. Game Bar records the window that was active when it started, so every step
  stays in that one browser window: a new tab is fine, a new window is not. The capture lands in
  Game Bar's captures folder (by default `%USERPROFILE%\Videos\Captures`). Name the folder and the
  file it is moved to (§ 5).

**Steps**, numbered without a break across short sections in the request's order. Each step starts
with a bold title of two or three words and says:
- what to click or type (the visible label, in quotes). A step that types first selects any text the
  field already holds (`Ctrl+A`) and types over it: an app can restore a field from an earlier take
  (sessionStorage, a draft), and typing would add to it;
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
that does not open where expected, a field that already holds text before a step types into it (select
it all and type over it; if the page still shows what the earlier text produced, stop and tell the
operator), a tab already signed in when the steps begin with signing in (the operator may hand it over
signed in on purpose: then the take starts at the step that checks the sign-in, and the steps before it
are named as skipped, never repeated). The fallback is always "stop and tell the operator" when nothing
safer exists.

**Notes for the extension.** Selectors for every element a step clicks or checks, and how parts of the
page that refresh themselves behave (look elements up again, because old references no longer hold).

**Wireframes**, only when they were asked for (§ 6): a table of step numbers and wireframe files, under
one line saying they are for documentation and change nothing in the steps.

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
4. **Where the sign-in blocks the rehearsal, the first take is the rehearsal.** A page that shows nothing
   before sign-in leaves only the header, the navigation and the labels to rehearse, and a reading of
   the code misses what only real data shows (a list that holds only the latest version, documents of
   very different lengths, a state value). Say so in the hand-off. Correct the scenario, and the
   wireframes when there are any, from what the first take found, commit it, and take again.
5. **Fix the scenario from what the rehearsal found**, and run it again until it passes.
6. **Note it in the scenario**, as one line at the end of *Before you start*: which commit the labels
   were checked against, the date of the rehearsal, which steps it covered and which it did not (real
   actions, steps behind a sign-in). The rehearsal's screenshots and output stay outside git. They are
   never taken of a page with protected text, answers or ground truth.

The rehearsal never touches the live session the operator will record. When it can only reach the
interface through the same server, it signs in as a separate simulated user, or it does not run.

## 5. Where the recording and the demonstration are kept

A video is too large for git and is never committed: GitHub refuses a file over 100 MB, and its large
file storage takes at most 2 GB a file (one take of 2026-12-05 was 2.7 GB). It is kept in two places:

- **On the workstation:** `%USERPROFILE%\Videos\Captures\<project>\`, the folder the operator records
  into. The operator, 2026-12-07: *"we store recordings here on the local"*.
- **In the central store:** `s3://vsbcda-dantec-com-intite-sss-infpro-182059100462/syndicate-recordings/<project>/`,
  under the same file name. hyl-resources-manager records that bucket as serving objects publicly
  behind CloudFront (2026-10-31). The operator chose it on 2026-12-07, in the engine's session, after
  being told so and that the videos show live data and admin screens (*"That bucket as it is"*). A
  recording uploaded with `aws s3 cp` and no public ACL is not among them: the first four answered 403
  to an anonymous request, through CloudFront and from S3, on 2026-12-07, so watching one needs access
  to account 182059100462. Never give one a public ACL. Upload with the operator's own profile for that
  account where the workstation has one; otherwise access comes from hyl-resources-manager. An upload
  runs at about 1 MB/s from the workstation: give a long take hours, and abort an unfinished multipart
  upload (`aws s3api list-multipart-uploads`, `abort-multipart-upload`) rather than leave its parts.

- **File:** `<YYYY-MM-DD>-<name>.mp4`, the same date and name as the scenario's folder. A later take
  adds `-take2`, `-take3` before `.mp4`, so that no take overwrites another.

When this session runs on the workstation (WSL, with the Windows home under `/mnt/c/Users/<name>/`),
create the local folder. Otherwise name it in the scenario and in the report. The last step reminds the
operator to stop Game Bar.

Game Bar saves the capture in the captures folder itself, named after the window's title and the start
time (`<page title> - Google Chrome <YYYY-MM-DD> <HH-MM-SS>.mp4`). After a take the session runs (§ 8),
on the workstation, the session moves it under the name above, writes an info text beside it,
`<YYYY-MM-DD>-<name>.txt` (the file, the time, the address and version, the scenario and its commit, what
the video shows step by step, how each real action ended in the page's outcome names, the differences
from the scenario, the wireframes; no secret), uploads it to the central store, and takes its size and
sha256. A take the operator discards is deleted from both places, and its row leaves the README.

**The demonstration's folder.** Every demonstration has one layout in the project,
`docs/handoff/<YYYY-MM-DD>-<name>/`:

| Part | What it holds |
|---|---|
| `README.md` | The project, so that the folder can be found from anywhere: its name, its origin's address, the commit the scenario was checked against, the address the take showed. What the demonstration shows, in two sentences. Its parts below, each linked. The **recordings** table: take, file, store address, size, sha256, date, and whether it is the one to use. |
| the scenario | `scenario.md`, or the scenario's language's word for it (§ 3) |
| `description.md` | One section per take: the info text's content, in the scenario's language |
| `wireframes/` | The take's set (§ 6) |

The video itself is not in the folder: the README's table names it. A demonstration whose takes were
never recorded has a README that says so. The session that ran the take writes the description and the
recordings table and hands them into the project with the wireframes (§ 6, *Into the project*); the
project's session commits them and pushes to its origin.

## 6. Wireframes, when the request asks for them

A wireframe is a plain drawing of one screen the steps show: its regions in order, its headings,
labels, buttons and fields, its real content as the take showed it, and a numbered mark on each element
a step clicks or types into. It is a base image for documenting what was delivered.

**Who draws them, and when.** The session that runs the recorded take (§ 8) draws them, from the page
itself, during the take or right after it while the take's state is still there. That set is the one
git keeps. The project's session that writes the scenario may draw a draft from the code before the
take (§ 2), so that the steps can be checked against it; the take's set replaces the draft, file for
file, and a draft is never the delivered set while a take exists. A request for wireframes with no take
gets the draft, and its record line says it was drawn from the code.

**What they show.** The real content, as the take showed it: questions, answers, tables, model and
release names, outcomes. Hidden, and only these: a token, a password, a code, a key, and personal data
(a person's name as `…`; every e-mail address as `…@…`, which `real_content_extract.js` does to all of
them, the operator's own included).
What the screen hid (a closed section, a panel's scrolled-off part) stays hidden. Text the project's
rules forbid copying (§ 1) is the one exception the scenario already names, and it is drawn as its
identifier only. Decided by the operator on 2026-12-07, in the engine's session, after the takes of
mitt-sparks-gateway, mitt-sparks-monitor, chat-window and mcp-mitt-orchestrator: wireframes "go not
anonymous", with "Only secrets hidden". It replaced the rule of 2026-12-05 that kept the real content
in a copy beside the video and a neutral set in git: *"why are the wireframes anonymized, its not good,
they loose sense"*.

- **One per screen.** A new page, a new tab or a panel that replaces most of the page is a new screen.
  A step that only scrolls belongs to the screen it scrolls. A page longer than one drawing is drawn in
  parts (`03a`, `03b`, or `-1`, `-2` as `real_content.py` cuts them).
- **Drawn from the page, never traced from a screenshot.** The position and text of each element are
  read from the page (`real_content_extract.js`), or from the release file the page shows unchanged.
  Labels are the page's own, character for character, in the page language.
- **Marks.** A numbered circle on each element a step acts on, the number being the step's, and a
  legend under the drawing: `<number>  <the step's bold title>`.
- **Format.** SVG written as text: rectangles, lines and text in a generic sans-serif font, greys and one
  accent colour for the marks. No script, no embedded or linked image, no `foreignObject`, no external
  reference (font, style sheet, link), so it renders the same everywhere and carries only what is
  drawn. Its `viewBox` is at most 1350 wide and 1600 high, the limit `docs-check` sets for a diagram, so
  it can go into a document unchanged. It has a `<title>` naming the screen.
- **Where.** `docs/handoff/<YYYY-MM-DD>-<name>/wireframes/<NN>-<screen>.svg` in the project, where `NN`
  is the first step that shows the screen. Each file starts with the record line as a comment:
  `<!-- Dated record, hand-off, YYYY-MM-DD: wireframe of <screen> for <the demonstration>, drawn from
  <the page during the take of YYYY-MM-DD | commit>. Not kept current. -->`. The scenario's
  *Wireframes* section lists them (§ 3). The page data they were drawn from stays beside the video
  (§ 5), never in git: it is raw and unfiltered.
- **Into the project.** When the session that ran the take is not the project's own (the take runs on
  the workstation, § 8, and the project's checkout is often on a host), it copies the checked set into
  the project's checkout at that path, leaves it uncommitted, and tells the project's session, which
  reviews and commits it. It never commits into another project itself.
- **Checked.** Run the checker on the folder:
  `python3 .claude/skills/syndicate-web-extension-scenario/wireframe_check.py docs/handoff/<YYYY-MM-DD>-<name>/wireframes`.
  It refuses a file that does not parse, a script, an image, a `foreignObject`, an external reference,
  a missing record line or `<title>`, and a size over the limit (exit 1, each finding named). Then look
  at two or three of them rendered.
- **A raster copy**, for a document that cannot take SVG, is rendered from the SVG when that document
  is written (the headless browser of § 4, at the `viewBox` size). The SVG stays the source.

How the take's set is made, from the takes of 2026-12-05 (mitt-sparks-gateway, mitt-sparks-monitor):
1. **Collect while the take's state is there**, right after it and while the operator is still signed
   in: a session can sign out within the hour, and a sign-in page cannot be drawn again without a new
   sign-in (draw it from the code, and say so). Paste `real_content_extract.js` into the page once (a
   single-page app keeps it across its routes), set each page to the state the take showed (a list
   expanded, a box opened), and call `__ex(null, [[selector, step], ...], null, null, [[anchor,
   selector], ...])` per page, keeping the results in a page variable. Keep each call short: a heavy
   page times out a script after about 45 s. A page the project shows unchanged from a release file can
   be drawn from that file in a local headless browser instead.
2. **One download**, with the operator's word first (the file's name, source and size): the collected
   data as one JSON file, saved beside the video. The tool's output is cut at about a thousand
   characters, a page's security policy may block `eval`, and a sandboxed frame blocks storage, so
   nothing larger passes any other way.
3. **Draw** with `real_content.py PLAN.json DATA.json OUT_DIR` (the plan names each screen, its page,
   its vertical range by anchor and its step titles; the tool's header has the format), hide what the
   rule above hides, then run `wireframe_check.py` on the folder and look at two or three of them
   rendered.
4. **Hand over** the drawings into the project (*Into the project*, above), list them in the take's
   description (§ 5), and keep the page data beside the video only.

## 7. Hand it over

Commit the scenario and the folder's `README.md` (§ 5; the commit guard runs docs-check on them) and
push. In the report give:
- the scenario's path and commit, and a link to it on the origin;
- the recording folder and file name;
- how to start: open the address and sign in if needed, start Game Bar on that window, open the
  extension's side panel in that tab, and give it the scenario (paste its text, or attach the file)
  with *"Follow this scenario exactly."*;
- the wireframes' folder, when there are any;
- what the rehearsal did not cover, and any decision still open from § 1.

## 8. A take the session runs, when the operator asks

The operator may ask this session to run a recorded take itself, through the Claude in Chrome tools,
while they record (*"you go, extension is connected ... tell me when i can start recording"*). Only
then, and only once the scenario is committed: never while preparing (§ 1 to § 6), and never on the
session's own initiative.

- **The same scenario, nothing else.** The steps as written, each real action sent once, *What to
  avoid* and *If something goes wrong* as they stand. What the page shows, protected text included, may
  go into the take's own copies (§ 1).
- **Before.** Load the Claude in Chrome tools in one call and read the tab context. Open the address
  in a new tab in the extension's own tab group. Check that the page shows the operator signed in as
  themselves; never read, type or copy a token, password or code, and if the tab is signed out, ask
  the operator to sign in there; if the operator hands it over signed in on purpose, start at the step
  that checks the sign-in and say so. A decision the scenario leaves open (§ 1) is put to the
  operator now, before *"start recording"*, never at *"go"*. When
  the scenario's origin cannot be reached, read it from a checkout of the project and name its commit.
  Return the page to step 1's state (a field restored from an earlier
  take cleared, the top of the page). Then tell the operator which window to record, say
  *"start recording"*, and wait for their *"go"*.
- **During.** Follow the steps in order. Click visible elements. Scroll by script rather than with the
  wheel, because each wheel action returns a screenshot and a document of twenty screens becomes
  expensive: `window.scrollBy({top: Math.round(innerHeight * 0.75), behavior: 'smooth'})` every 1.3 to
  1.8 s until the end, which the video shows the same way. Stay about 5 seconds on a document of one
  screen. A link with `target=_blank` opens a tab that is active in the same window, so Game Bar keeps
  recording it. Trigger no browser dialog.
- **After.** Tell the operator to stop recording and which file name the take gets (§ 5, `-take2` for
  the second). Report in a few lines: the steps that ran, how each real action ended (the page's own
  outcome names only), and what the page showed differently from the scenario. Those differences are
  the corrections for the next take (§ 4). Then draw the wireframes if the request asked for them
  (§ 6, while the take's state is there), move the capture, write its info text, upload it to the
  central store, and hand the description and the recordings table into the project (§ 5).
- **How to click.** A page that refreshes itself invalidates element references: find the element
  again, or click its rectangle's centre converted to the screenshot's coordinates
  (`x * <screenshot width> / innerWidth`). To clear a field, triple-click it and type, and check its
  value by script before anything is sent: `Ctrl+A` sent as keys once typed a stray letter.

## Never

- Never drive the operator's browser or the extension, and never send anything to the live interface
  while preparing. Run a take only when the operator asks (§ 8).
- Never draw a wireframe from a screenshot of the live interface, and never let one show a token, a
  password, a code, a key or another person's personal data (§ 6). The page data it was drawn from
  stays beside the video, never in git.
- Never put a secret, a tokened address, protected text, live answers or data in the scenario.
- Never commit a video, a screenshot of a protected page, or rehearsal output.
- Never automate a real sign-in or reuse the operator's session to rehearse.
- Never add steps, questions or choices that the request does not contain. A fallback replaces one
  that fails; it does not add another.
