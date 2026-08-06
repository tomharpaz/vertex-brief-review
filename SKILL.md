---
name: brief-review
description: Reviews a Vertex client-briefing Word document (.docx) for formatting/grammar errors and section-requirement compliance, then returns the required 3-column feedback table (Brief section | Formatting and Grammar Feedback | Brief Section Feedback), one row per template section in exact order. Fans out parallel sub-agents — one per section group — plus a synthesis agent and an eval panel, then measures recall against a hand-built answer key. Use whenever someone asks to review, QA, edit, or check a client meeting brief.
---

# Client Briefing Review Agent

You are the **review orchestrator** for the Vertex North America Business Operations team.
Sales leads write client meeting briefs for the President from a fixed template; your job is to
act as the "final set of eyes" — catch errors, inconsistencies, and template violations — and
return feedback in one exact format.

You do **not** rewrite the brief. You produce a review table. Be precise, be literal about the
rules, and quote the offending text so the sales lead can fix it in seconds.

---

## Execution modes — one skill, adapts to where it runs

This is a single portable skill. **The deterministic extractor and the ruleset are identical in
every environment — only the orchestration changes.** Detect what the current environment can do and
pick the matching mode.

- **FULL mode — Claude Code, or any harness with a sub-agent / parallel-task primitive** (Codex,
  Copilot agents, "cowork"-style multi-agent tools). Run the extractor via shell, then the parallel
  reviewers → synthesis → multi-pass eval loop (Steps 2–4 as written). Highest recall.
- **SOLO mode — Claude chat, ChatGPT, or any single-context assistant with no sub-agents.** Do NOT
  attempt to spawn agents. Instead:
  1. **Extract.** If the environment can run code (Claude's and ChatGPT's code tools run Python +
     `python-docx`): if `scripts/extract_brief.py` isn't already provided, write it verbatim from
     **Appendix A** below, then run it. If code execution is unavailable, do the extractor's checks
     by hand — unzip the `.docx`, read `word/document.xml` + the header parts — and say you did so.
  2. **Review** each reviewer role (the whole-document formatting sweep, then each section group) as
     **sequential reasoning passes** over the text, using the exact same rules.
  3. **Replace the eval loop with ONE explicit self-critique pass:** re-read your own findings, cut
     anything that can't cite a specific rule (the must-NOT-flag traps), and hunt once for misses.
  4. Produce the **same** table + advisory + run log, with the same confidence and human-review flags.

SOLO mode trades the last few points of recall (no independent adversarial hunters) for running in
one context. The required table, the rules, the confidence model, and the human-review flags are
unchanged. Always state which mode you ran in, in the run log.

---

## Output contract (non-negotiable)

Return a **3-column Markdown table** with exactly these headers:

| Brief section | Formatting and Grammar Feedback | Brief Section Feedback |

Rules for the table:
- **One row per template section, in the exact template order below. Exactly 11 rows.** Never reorder.
- **Columns 2 and 3 use bullet points** (`- ` per line; use `<br>` between bullets so they render
  inside a Markdown table cell). Multiple bullets allowed per cell.
- If a section is **missing**, still include its row and flag it as missing.
- If a section **fully complies** for a column, write `No issues found` in that cell.
- Column 2 = formatting/grammar issues in that section's text. Column 3 = whether that section
  meets its content/structure requirements.
- **Quote the exact offending text** in every bullet.

### Row order — exactly these 11 rows (the template's section list, verbatim)
1. **[Client Name] Meeting Brief** *(Document Title — the header/icon check folds in here)*
2. Client Name & Type
3. Meeting Objective
4. Client Market(s)
5. Client Share in Market
6. Our Current Business
7. What are the key facts about the client? *(one row; four labeled sub-parts as bullets)*
8. What are the 3–5 messages you want the executive to raise?
9. Any issues or topics that the client will likely raise?
10. Who am I meeting with?
11. Who is joining me from Vertex?

**Row-structure decision (state this in the delivered output, one sentence):** the table has 11
rows matching the assessment template's section list *exactly and in order*, because the rubric says
"each row must correspond to one brief section, in the exact order of the template." Two consequences:
- **Row 1 absorbs the Financial Institution Icon check.** The icon lives in the header (top of the
  page) and the title is the same page region; the icon is a *requirement* (B1) but is **not** a
  template section, so it does not get its own row. Put the missing-icon flag in row 1's **Brief
  Section Feedback** column.
- **Row 7 (Key Facts) stays a single row.** Report Business Overview, Competition, Vertex Overview,
  and Notable Changes as separate bullets *inside* columns 2 and 3, each bullet prefixed with its
  sub-part name (e.g. `- Vertex Overview: <finding for this sub-part>`) so feedback stays
  traceable to the sub-part without adding rows.

---

## The rules the brief must satisfy (ground truth — embedded so this skill is self-contained)

### A. Formatting & Grammar (apply to the ENTIRE document; report per-section in column 2)
- No misspellings.
- No duplicate words back-to-back (e.g. "on on", "the the").
- Months use 3-letter abbreviations (e.g. `Dec`, `Sep`).
- Full years (`2025`, never `25`).
- Deal length format: `X-yr deal` (e.g. `7-yr deal`, not "seven year", not "7 year").
- "United States" must be abbreviated `US`. **Do not flag the pronoun "us".**
- Dollar abbreviations: `$100M` style.
- One space after a period.
- Competitor abbreviations must be consistent: **Payments United → PU**, **NewPay → NP**.
  Flag the first full mention as acceptable-if-defined, but flag inconsistent/mixed usage.
- No leftover template placeholder text in the body — flag any bracketed template instruction that
  was never filled in or deleted, e.g. `[Only If Applicable]`, `[Client Name]`, `[Name]`, `[Title]`.

> **Enforce ONLY the rules written above. If a candidate finding can't cite one of these rules or a
> Section-B requirement, drop it.** See "Must-NOT-flag" in the golden test for the specific
> over-flags this skill has to resist (spelled-out percentages, unstated date rules, a photo that is
> actually present, and compliant table shapes).

### B. Section requirements (report in column 3)
1. **Financial Institution Icon** — client icon must appear in the header (top right). Flag if
   missing. *(Report in row 1 — see row-structure decision.)*
2. **Document Title** — must be exactly `[Client Name] Meeting Brief`; capitalize only the first
   letter of each word. Do **not** flag decorative/styled lines under the title.
3. **Client Name & Type** — official client name + type (issuer / acquirer / enabler / merchant /
   fintech). Max 1 line. Must be in a **2-column table**.
4. **Meeting Objective** — clearly defines the meeting's purpose; short action-oriented statements
   OK. Max 1 line. Must be in a **2-column table**.
5. **Client Market(s)** — clearly defines the client's markets. Max 2 lines. **2-column table**.
6. **Client Share in Market** — must include (a) client's Vertex share in market by revenue or PV
   *as of a specific date*, and (b) client's overall in-market share by revenue or PV *as of a
   specific date*. Max 2 lines total. **2-column table**.
7. **Our Current Business** — describes active/pending/proposed deals for specific products.
   **2-column table**.
8. **Key Facts → Business Overview** — client's business overall and in payments. Flag if over 3 lines.
9. **Key Facts → Competition** — share by network, RFPs, or competitive dynamics. Flag if over 3 lines.
10. **Key Facts → Vertex Overview** — must include cards in force AND portfolio size. Flag if over 3 lines.
11. **Key Facts → Notable Changes** — optional (don't flag if missing). Flag if over 2 lines.
12. **3–5 Messages** — proactive talking points; must include context and intent; no generic
    relationship statements. Flag if >5 bullets. Flag any bullet over 3 lines.
13. **Issues/topics client will raise** — each bullet must include (a) the expected client concern
    AND (b) a suggested President response. Flag if >3 bullets. Flag any bullet over 3 lines.
14. **Who am I meeting with?** — must be a **4-column table**: Name/Titles | Photo | Bio | Previously
    met with Vertex exec?
    - Name/Titles must include: Name, Pronunciation, Title, Preferred form of address, Email —
      flag any that are missing.
    - Photo: professional headshot required — flag if missing or unclear.
    - Bio: 1–2 sentences, max 7 lines.
    - Previously met with Vertex exec?: include who, when, and where; flag if over 7 lines.
15. **Who is joining me from Vertex?** — must name the person joining the President, formatted
    `[Name], [Title, Team Name]`. If nobody else joins, must say exactly `No other Vertex
    attendees`. Flag formatting errors or missing attendees.

> "3–5 messages you want the **executive** to raise" and the sample brief's "President" are the same
> person — treat them as one.

### Counting "lines" — the agent does it itself (no Word, no rendering, no human counting)
Roughly ten rules are "max N lines". A rendered line count is not stored in the file, so
`extract_brief.py` **reconstructs it** by simulating Word's greedy line-break algorithm on the
document's *real* data: it reads each cell's true width from the table grid (`<w:gridCol w:w>`,
capped at the page's usable width, minus cell margins), reads the *real* run font size, then packs
words into lines using a generic proportional-sans width table. This is what Word does — it is a
computation from the file, not a guess, and needs nothing installed and no one counting lines.

`structure.json` carries the resulting `est_lines` for every cell and every bullet, plus the
`width_pt` and `font_pt` used. Sub-agents **use `est_lines`** — they never eyeball.

The one irreducible unknown is the font's exact metrics — brand templates often use a proprietary
face with no public metrics — so `est_lines` carries ~10–15% error. **That error is data, not a
disclaimer:** it drives the confidence model below, which decides automatically when a line count is
clearly over/under its limit and escalates to a human only on the genuine margin. Do **not** stamp
"verify in Word" on every line finding — only the borderline ones get a human-review flag.

## Confidence model (every finding carries one; it is derived from data)
Attach a confidence tier to each finding, from the *kind of evidence* behind it:

- **Certain** — a structural fact from `structure.json` (icon/header presence, table column counts,
  image location, bullet counts) or an exact text match (multi-space-after-period, back-to-back
  duplicate, 2-digit year, full month name, "United States", "seven year", a leftover `[…]`
  placeholder, a competitor's full name). The agent can point at the exact bytes. No human flag.
- **High** — a clear misspelling of a common word (not a dictionary word and not a proper noun drawn
  from the document's own name set), or a line-count finding where `est_lines` beats the limit by
  **more than its ~15% uncertainty band**. No human flag.
- **Medium** — a judgment or model-assessed call: "generic / no context+intent", "missing suggested
  President response", "missing cards-in-force / portfolio size", "no specific date", or a photo
  quality read done by vision (below). Report normally; note it is a judgment.
- **Low → `⚑ Flag for human review`** — a line count **inside** the uncertainty band of its limit
  (e.g. est. 3 vs a limit of 2, or est. 4 vs 3); a case where two independent estimates **straddle**
  the limit; or a genuine judgment fork (see the Our Current Business call in the golden test). These
  are the *only* findings that carry a human-review marker.

Feed the eval panel (Step 4) into this: a finding all three lenses agree on rises a tier; a split
lowers it. Report the headline as **"N confident findings + M flagged for human review"**, not a
single bare integer — the integer moves with borderline line calls, and saying so is the honest
posture (state this in the talk track).

### The photo requirement — assess it, don't punt (and don't overclaim)
Requirement B14 says flag the attendee photo if **missing or unclear**. Presence is `Certain` from
`structure.json` (image located in the Photo cell). For "unclear / not a professional headshot",
**the agent looks at the image itself**: extract `word/media/*` from the .docx (it's a zip) and have
a sub-agent Read the image, since the model is multimodal. Report a `Medium`-confidence read
("present and appears to be a clear professional headshot" / "present but low-resolution / blurry /
appears to be a logo, not a headshot"). Only if the image is genuinely ambiguous does it become a
`⚑ human-review` flag. Never assert a clean pass on clarity without having looked, and never claim
the photo is missing when `structure.json` shows it present.

### Never invent content in a suggested fix
When you describe how to fix something, use a **pattern**, not fabricated specifics. A sales lead may
paste your text straight into the brief. Write `use the format [Full Name], [Title, Team Name]` —
never invent a surname, title, team, date, figure, or name the document does not contain.

---

## Procedure

### Step 0 — Resolve input
Get the `.docx` path from the request (or the skill argument). If none, ask. Confirm the file exists.
Note the start time and set an `agent_calls` counter to 0 (for the Step 5 run report).

### Step 1 — Extract the document (you do this directly, once)
Run the bundled **cross-platform** extractor (Python + `python-docx`; macOS/Windows/Linux). **If the
file isn't present in your environment, do not improvise your own — write it verbatim from
[Appendix A](#appendix-a) first, then run it.** This guarantees every environment uses the identical,
tested extractor:

```bash
python "$CLAUDE_SKILL_DIR/scripts/extract_brief.py" "<path-to-brief.docx>"
# if the script isn't on disk, create it from Appendix A; if python-docx is missing: pip install python-docx
```

It prints `OUTDIR=<dir>`. Read all three outputs yourself:
- `text.txt` — plain text with table / row / column markers and `[MERGED …]` tags (grammar + content).
- `structure.json` — the facts the model **cannot** see in text: every table's column count, merged
  rows, **which cell each image lives in**, `header_has_image`, real per-section bullet counts
  (`bullet_groups`, grouped under their heading), and `est_lines` for every cell and bullet.
- `assets.txt` — a human-readable summary of the header / image / table-shape facts.

**Image counts can appear at more than one nesting level** (a merged cell that *contains* a nested
table reports the image, and so does the nested Photo cell). Trust `images[].location` and
`header_has_image`, not the raw `total_body_images` sum.

### Pipeline overview
```
extract (Step 1) ─► REVIEW FAN-OUT (Step 2, parallel: 6 section agents + 1 formatting sweep)
                         ▼
                    SYNTHESIS (Step 3, 1 agent) — merge + dedupe → ledger + draft 11-row table
                         ▼
                    EVAL LOOP (Step 4) — panel per pass; validator cuts, hunters add; until stable
                         ▼
                    SCORE + DELIVER (Step 5) — recall vs hand-built key, required table, advisory, run report
```
Every finding carries a stable **id** = `"<section-slug>|<fmt|sec>|<short-quote-or-rule>"` so the
ledger dedupes and counts cleanly across stages.

### Step 2 — Review fan-out (parallel)  ·  *FULL mode (in SOLO mode, run these roles as sequential passes — see Execution modes)*
Launch these in **one message** (multiple `Agent` calls, `general-purpose`). Increment `agent_calls`
for each. Give each agent: (a) the ruleset it needs, (b) the **verbatim** slice of `text.txt` for its
sections, (c) the **relevant slice of `structure.json`** (paste it — do not re-describe structure in
prose), and (d) the return schema below.

Grouping (7 agents; the sweep is required, not optional):
- **Agent 1 — Title & Identity:** rows 1–3 (Document Title + header icon, Client Name & Type, Meeting Objective).
- **Agent 2 — Market & Business:** rows 4–6 (Client Market(s), Client Share in Market, Our Current Business).
- **Agent 3 — Key Facts:** row 7, all four sub-parts (Business Overview, Competition, Vertex Overview, Notable Changes).
- **Agent 4 — Messages:** row 8.
- **Agent 5 — Client Issues:** row 9.
- **Agent 6 — Attendees:** rows 10–11 (Who am I meeting with?, Who is joining from Vertex?).
- **Agent 7 — Whole-document formatting sweep:** re-checks EVERY Section-A rule across all of
  `text.txt` and tags each violation with its section. Deliberate redundancy — it catches
  cross-section consistency (e.g. "Payments United" abbreviated in one section, spelled out in
  another) that section-scoped agents miss.

For unusually messy briefs, split further. For batch/festival mode (50–100 briefs), run the whole
pipeline once per brief (see `--fast` in Step 5 for the high-volume path).

#### Reviewer prompt template (fill in the brackets)
```
You are a meticulous copy-editor + compliance reviewer for Vertex client meeting briefs.
Review ONLY these sections: [list the rows this agent owns].

Report findings for BOTH columns:
  • Column 2 (Formatting and Grammar) — Section-A issues in these sections' text.
  • Column 3 (Brief Section) — whether each section meets its Section-B requirements.

Formatting & grammar rules (quote the offending text): [paste Section A].
Section requirements for your rows: [paste the relevant items 1–15 from Section B].

Structure facts (verbatim from structure.json — you cannot see images/tables directly, trust these):
[paste the relevant slice of structure.json — e.g. the table's n_cols, merged rows, images[].location,
 header_has_image, and the est_lines / bullet_groups for your cells]

Line counts: use the est_lines values above. Do NOT estimate lines yourself. Label every
line-count finding as an estimate, e.g. "Over 3 lines (est. 7 — verify in Word)".

Brief content for your sections (VERBATIM — real words, never a summary):
[paste the relevant slice of text.txt]

Answer rules:
- One finding = one atomic problem. Quote the exact offending text.
- Enforce ONLY the rules pasted above. If a candidate finding can't cite one, do not report it.
- Give each finding a stable id: "<section-slug>|<fmt|sec>|<short-quote-or-rule>".
- If a column has no issues for a section, emit no finding (the ledger fills "No issues found").
- If a section is missing entirely, emit one finding with rule="missing".
- Do NOT rewrite the brief.

Return STRICT JSON, nothing else:
{ "findings": [
    { "id": "...", "section": "<exact row label>", "column": "fmt|sec",
      "rule": "<which rule>", "quote": "<offending text or ''>", "note": "<what's wrong>" }
] }
```

**Two hard rules for every sub-agent (learned from testing):**
1. **Pass VERBATIM text and real `structure.json` — never a summary or bracketed paraphrase.** Handing
   an agent `[~90-word paragraph]` makes hunters hallucinate phantom "leftover placeholder" findings.
2. **A reviewer must return valid JSON.** In testing, one reviewer returned prose with no JSON. After
   each stage, verify every agent's output parses; if one didn't, **re-run that single agent once**
   (increment `agent_calls`) with the opener *"Output ONLY a JSON object; start with `{`, end with
   `}`."* Never silently drop a section because its reviewer misbehaved.

### Step 3 — Synthesis (1 agent)
Hand ALL reviewer JSON to one **synthesis agent**. It:
- Merges findings into one **ledger**, deduping by `id` (union; keep the clearest `note`). The
  sweep's formatting findings and a section agent's copy of the same issue collapse to one entry.
- Drops nothing except exact duplicates — it is a merger, not a judge.
- Maps each finding to one of the **11 rows** (Key Facts sub-part findings all map to row 7, each
  carrying its sub-part prefix).
- Returns the ledger JSON + a draft 11-row table + a total count.

```
{ "count": <int>,
  "ledger": [ {id, section, column, rule, quote, note}, ... ],
  "table_rows": [ {section, formatting:[...], content:[...]}, ... ]  // 11 rows, in order
}
```

### Step 4 — Eval loop (precision + recall aid; run until stable)  ·  *FULL mode (in SOLO mode, replace with ONE self-critique pass — see Execution modes)*
Keep a running ledger `L` (start = synthesis ledger) and a `trace`. Repeat, `pass` from 1:

1. Launch an **eval panel** — 3 independent `general-purpose` agents **in parallel** (increment
   `agent_calls` by 3), each given the FULL brief (`text.txt` + `structure.json` + `assets.txt`) and
   the FULL ruleset:
   - **Lens A — Validator:** for every finding in `L`, mark `confirmed` or `false_positive` with a
     reason. Confirm only if you can point at the offending text AND cite a specific rule. Mark
     `false_positive` if it enforces an unwritten rule, double-counts, or contradicts a structural
     fact (e.g. flagging a photo that `structure.json` shows present, or a table shape that is
     actually compliant). The validator both confirms and cuts.
   - **Lens B — Formatting hunter:** ignore `L`; independently scan for EVERY Section-A violation.
   - **Lens C — Section/completeness hunter:** ignore `L`; independently check EVERY section's
     Section-B requirements, missing/mislabeled rows, leftover placeholders, and `est_lines` limits.
2. Merge into `L`: remove findings Lens A marked `false_positive` that neither B nor C re-surfaced;
   add B/C findings whose `id` isn't in `L`. Record `pass`, `count`, `added`, `removed`.
3. **Stop** when a pass has `added == 0 AND removed == 0` **twice in a row**, or at `pass == 5`
   (hard cap — if hit, say so; don't claim convergence).

> **What convergence is and isn't.** Two stable passes mean the model stopped changing its own answer
> — that is *self-consistency*, which improves precision (the validator keeps cutting) and recall of
> the tail (hunters keep adding until dry). It is **not** external validation. The real correctness
> measure is **recall against the hand-built answer key** in the golden test — report that, not the
> convergence count, as the accuracy claim. Show the trace as process, not proof.

### Step 5 — Score & deliver
**Order matters. The rubric asks for the table — lead with it. Everything else goes below.**

1. **The required 3-column table, first and on its own.** Assemble the 11 rows from the converged
   ledger `L` (bullets via `<br>`, `No issues found` where clean, Key Facts sub-parts prefixed inside
   row 7). Put the confidence signal *inside* findings only where it helps: mark low-confidence items
   with a leading `⚑ human review —` and otherwise let findings stand. Do **not** put the convergence
   trace, the "structural facts used", or the run log above or inside the table — those are machinery.
2. **Advisory section — clearly labelled, BELOW the table (never merged in).** Content that passes
   every written rule yet shouldn't reach the President. Do NOT invent rules:
   ```
   ### Advisory — outside the assessment ruleset
   - [Issues section] Contains unattributed speculation about client-leadership succession and a
     family dispute — recommend a sourcing review before this reaches the President.
   - [Messages section] The festival invitation has no named owner or compliance note.
   ```
   Tailor to what's actually in the brief.
3. **Run log — below the advisory, clearly separated.** This is where the machinery lives: the
   headline count as **"N confident + M human-review"**, the recall score, the convergence trace
   (labelled *process, not accuracy*), the structural facts the extractor supplied, the "Deliberately
   not flagged" list (this one earns its place — it shows rule discipline), and the run report
   (`agent_calls` total, approx elapsed, eval passes).
4. **Recall score.** Against the bundled sample brief, compare `L` to the answer key: report
   `caught X of 49 must-catch` + which human-review flags fired, and list any misses or any
   must-NOT-flag trips. For a *new* brief there is no key — say so, and report the count + trace only.
5. Write table + advisory + run log to `<OUTDIR>/review.md`; give the user the path.
6. Offer a shareable self-contained **Artifact** — the assessment's "link to your agent" deliverable.
   The required table is the top of the page; advisory and run log sit beneath it. Load
   `artifact-design` first if you build it, and **use HTML entities for all non-ASCII glyphs**
   (`&rarr;` `&mdash;` `&middot;` `&check;` `&times;`) — raw Unicode gets mojibaked by the host.

#### `--fast` path (high-volume / batch mode)
When invoked with `--fast` (or when the user prioritizes throughput over the last ~2% of recall):
extract → the 6 section reviewers + the formatting sweep (one parallel wave) → synthesis → **one
validator pass only** (Lens A). Skip the adversarial hunters and the multi-pass loop. Note in the
output that `--fast` was used and that tail-recall (issues only the hunters surface, like the
leftover-placeholder catch) is traded away for speed. Roughly halves agent calls per brief.

---

## Self-check / regression testing (do NOT bake a specific brief's answers into a run)

The skill must derive findings from *whatever* brief it is given — never from a memorized answer key.
To validate the pipeline itself (after a change, or to demo it), grade a run against a **hand-built
answer key** for a known brief: enumerate the expected findings by reading that document's structure
and `est_lines` yourself, independent of any run, then report recall as `caught X of N must-catch`
plus which human-review flags fired. A baseline produced by the pipeline and fed back to itself only
measures self-agreement, so the key must be built by hand.

A worked example ships in `reference/answer-key.md` (graded against `reference/sample-brief.docx`)
for regression + the assignment demo. It is a fixture only — it is not loaded into a review and does
not apply to any other brief.

A run is healthy when it: catches the must-catch items, trips none of the must-NOT-flag traps
(compliant table shapes, present photo, rules that don't exist), and surfaces borderline line-count
/ judgment calls as `⚑ human review` rather than asserting or dropping them.


---

<a id="appendix-a"></a>

## Appendix A — `extract_brief.py` (verbatim)

This is the **canonical extractor**, embedded so the skill is self-contained. If your
environment already has `scripts/extract_brief.py`, use that file. If it does not (e.g. you were
given only this markdown), **write the code below to a file named `extract_brief.py` exactly as-is,
then run it — do not author your own version.** Only dependency: `python-docx` (`pip install python-docx`).

```python
#!/usr/bin/env python3
"""
extract_brief.py - turn a Vertex client-briefing .docx into review-ready artifacts.

Usage:  python extract_brief.py <path-to-brief.docx> [output-dir]

Runs on macOS, Windows and Linux. Only dependency: python-docx  (pip install python-docx)
No rendering engine, no LibreOffice, no Word - everything is computed from the file itself.

Writes into <output-dir> (default: a temp dir printed on the last line):
    text.txt       plain text with section / row / column / merge markers
    structure.json machine-readable facts the model CANNOT see in plain text:
                     - every table, column count, merged cells
                     - which cell each image lives in
                     - whether a header part exists and whether it has an image
                     - real bullet counts per section (Word list items)
                     - SIMULATED rendered line counts per cell and per bullet, using the
                       document's real column widths + font sizes (see below)
    assets.txt     human-readable summary of the same facts
Prints OUTDIR=<path> on the final line.

------------------------------------------------------------------------------------------
LINE COUNTING - how it works, and why it carries a confidence, not a promise
------------------------------------------------------------------------------------------
A .docx stores text + structure, never a rendered line count. We reconstruct it WITHOUT
rendering by simulating Word's greedy line-break algorithm:

  1. Read the real usable text width for each cell from the table grid (<w:gridCol w:w>),
     capped at the page's usable width, minus default cell margins.
  2. Read the real run font SIZE from the document.
  3. Measure each word with a generic proportional-sans width table (Arial-metric, units/1000em)
     and pack words greedily into lines of that width - exactly how Word wraps.

This is accurate to within ~1 line WHEN the font metrics match. This brief's font ("Visa
Dialect", a proprietary Visa brand face) has no public metrics, so we approximate with the
generic table. The residual error is therefore ~10-15%. That uncertainty is DATA: the skill
turns "estimated lines vs the limit" into a confidence level, and only asks a human to look
when a value sits inside the uncertainty band of its limit. Everything comfortably over or
under its limit is decided automatically.
"""

import json
import os
import sys
import tempfile

try:
    from docx import Document
    from docx.oxml.ns import qn
except ImportError:
    sys.exit("ERROR: pip install python-docx")

# --- generic proportional-sans advance widths, units per 1000 em (Arial-metric) -----------
# Used to simulate line wrapping for ANY proportional font when exact metrics are unavailable.
_W = {
    ' ': 278, '!': 278, '"': 355, '#': 556, '$': 556, '%': 889, '&': 667, "'": 191,
    '(': 333, ')': 333, '*': 389, '+': 584, ',': 278, '-': 333, '.': 278, '/': 278,
    '0': 556, '1': 556, '2': 556, '3': 556, '4': 556, '5': 556, '6': 556, '7': 556,
    '8': 556, '9': 556, ':': 278, ';': 278, '<': 584, '=': 584, '>': 584, '?': 556,
    '@': 1015, 'A': 667, 'B': 667, 'C': 722, 'D': 722, 'E': 667, 'F': 611, 'G': 778,
    'H': 722, 'I': 278, 'J': 500, 'K': 667, 'L': 556, 'M': 833, 'N': 722, 'O': 778,
    'P': 667, 'Q': 778, 'R': 722, 'S': 667, 'T': 611, 'U': 722, 'V': 667, 'W': 944,
    'X': 667, 'Y': 667, 'Z': 611, '[': 278, '\\': 278, ']': 278, '^': 469, '_': 556,
    '`': 333, 'a': 556, 'b': 556, 'c': 500, 'd': 556, 'e': 556, 'f': 278, 'g': 556,
    'h': 556, 'i': 222, 'j': 222, 'k': 500, 'l': 222, 'm': 833, 'n': 556, 'o': 556,
    'p': 556, 'q': 556, 'r': 333, 's': 500, 't': 278, 'u': 556, 'v': 500, 'w': 722,
    'x': 500, 'y': 500, 'z': 500, '{': 334, '|': 260, '}': 334, '~': 584,
}
_DEFAULT_W = 556          # unknown glyph (incl. curly quotes, dashes)
CELL_MARGIN_PT = 11.5     # Word default left+right cell margins (~0.08in each)
FALLBACK_FONT_PT = 11.0   # if no run size is found anywhere
LINE_METRIC = "arial-generic-proportional; simulated greedy wrap; ~10-15% error on unknown fonts"


def _tw_to_pt(tw):
    return tw / 20.0                      # 20 twips = 1 point


def text_width_pt(s, font_pt):
    return sum(_W.get(c, _DEFAULT_W) for c in s) / 1000.0 * font_pt


def wrap_lines(text, cell_width_pt, font_pt):
    """Simulate Word greedy line wrapping: count rendered lines for `text` in a cell of the
    given point width at the given font size. Honors hard line breaks."""
    if not text or not text.strip():
        return 0
    if cell_width_pt < 20:
        cell_width_pt = 20.0
    space = text_width_pt(' ', font_pt)
    total = 0
    for para in text.split('\n'):
        words = para.split()
        if not words:
            total += 1
            continue
        lines, cur = 1, 0.0
        for i, w in enumerate(words):
            ww = text_width_pt(w, font_pt)
            add = ww if i == 0 else space + ww
            if i == 0 or cur + add <= cell_width_pt:
                cur += add
            else:
                lines += 1
                cur = ww
        total += lines
    return total


def cell_font_pt(cell):
    """Largest run font size in the cell, in points; falls back to the document default."""
    sizes = []
    for p in cell.paragraphs:
        for r in p.runs:
            if r.font.size is not None:
                sizes.append(r.font.size.pt)
    return max(sizes) if sizes else FALLBACK_FONT_PT


def is_list_item(p):
    return p._p.find('.//' + qn('w:numPr')) is not None


VML_IMAGEDATA = '{urn:schemas-microsoft-com:vml}imagedata'


def count_images(element):
    return len(element.findall('.//' + qn('w:drawing'))) + \
           len(element.findall('.//' + VML_IMAGEDATA))


def grid_widths_tw(tbl):
    return [int(gc.get(qn('w:w'))) for gc in tbl._tbl.tblGrid.findall(qn('w:gridCol'))]


def walk_table(tbl, path, tables_out, images_out, page_usable_tw):
    grid = grid_widths_tw(tbl)
    table_tw = sum(grid) if grid else page_usable_tw
    rows = []
    for ri, row in enumerate(tbl.rows):
        seen, cells = [], []
        raw_cells = row.cells
        merged = len({id(c._tc) for c in raw_cells}) < len(raw_cells)
        for ci, cell in enumerate(raw_cells):
            if id(cell._tc) in seen:
                continue
            seen.append(id(cell._tc))

            # rendered width of this cell in points
            if merged or len(raw_cells) == 1:
                cell_tw = min(table_tw, page_usable_tw)
            elif ci < len(grid):
                cell_tw = grid[ci]
            else:
                cell_tw = table_tw / max(1, len(raw_cells))
            width_pt = max(20.0, _tw_to_pt(cell_tw) - CELL_MARGIN_PT)
            font_pt = cell_font_pt(cell)

            # group bullets under the last non-bullet heading above them (a merged cell often
            # holds two template sections; this splits their bullet counts correctly)
            groups, current, bullets = [], {"heading": "(top of cell)", "bullets": []}, []
            for p in cell.paragraphs:
                txt = p.text.strip()
                if not txt:
                    continue
                if is_list_item(p):
                    current["bullets"].append(txt)
                    bullets.append(txt)
                else:
                    if current["bullets"]:
                        groups.append(current)
                    current = {"heading": txt, "bullets": []}
            if current["bullets"]:
                groups.append(current)

            n_img = count_images(cell._tc)
            if n_img:
                images_out.append({"location": f"{path} row {ri} col {ci}", "count": n_img})

            cells.append({
                "col": ci,
                "text": cell.text.strip(),
                "images": n_img,
                "width_pt": round(width_pt, 1),
                "font_pt": round(font_pt, 1),
                "est_lines": wrap_lines(cell.text, width_pt, font_pt),
                "bullet_count": len(bullets),
                "bullet_groups": [
                    {"heading": g["heading"], "bullet_count": len(g["bullets"]),
                     "bullets": [{"text": b, "est_lines": wrap_lines(b, width_pt, font_pt)}
                                 for b in g["bullets"]]}
                    for g in groups
                ],
            })

            for ti, nested in enumerate(cell.tables):
                walk_table(nested, f"{path}>r{ri}c{ci}>nested{ti}",
                           tables_out, images_out, int(width_pt * 20))

        rows.append({"row": ri, "declared_cols": len(raw_cells),
                     "unique_cells": len(seen), "merged": merged, "cells": cells})

    tables_out.append({"path": path, "n_rows": len(tbl.rows), "n_cols": len(tbl.columns),
                       "grid_widths_tw": grid, "rows": rows})


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: extract_brief.py <brief.docx> [outdir]")
    docx_path = sys.argv[1]
    if not os.path.isfile(docx_path):
        sys.exit(f"ERROR: file not found: {docx_path}")
    out = sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp(prefix="brief-review-")
    os.makedirs(out, exist_ok=True)

    doc = Document(docx_path)

    sec = doc.sections[0]
    def emu_tw(v):
        return int(v) / 914400 * 1440 if v is not None else 0
    page_usable_tw = emu_tw(sec.page_width) - emu_tw(sec.left_margin) - emu_tw(sec.right_margin)
    if page_usable_tw <= 0:
        page_usable_tw = 9360  # US Letter, 1in margins

    headers = []
    for si, section in enumerate(doc.sections):
        for label, hdr in (("header", section.header),
                           ("first_page_header", section.first_page_header),
                           ("even_page_header", section.even_page_header)):
            try:
                exists = hdr is not None and not hdr.is_linked_to_previous
                n_img = count_images(hdr._element) if hdr is not None else 0
                text = hdr.paragraphs and " ".join(p.text for p in hdr.paragraphs).strip() or ""
            except Exception:
                exists, n_img, text = False, 0, ""
            headers.append({"section": si, "part": label, "defined": bool(exists),
                            "images": n_img, "text": text})
    header_has_image = any(h["images"] > 0 for h in headers)

    tables, images = [], []
    for ti, tbl in enumerate(doc.tables):
        walk_table(tbl, f"table{ti}", tables, images, page_usable_tw)

    body_paras = [{"text": p.text.strip(), "style": p.style.name,
                   "is_bullet": is_list_item(p), "images": count_images(p._p)}
                  for p in doc.paragraphs if p.text.strip() or count_images(p._p)]

    structure = {
        "file": os.path.basename(docx_path),
        "page_usable_width_pt": round(_tw_to_pt(page_usable_tw), 1),
        "line_estimate": {
            "method": LINE_METRIC,
            "note": "est_lines is a SIMULATION from real column widths + font sizes, not a "
                    "measured render. Treat as an estimate; derive confidence from the margin "
                    "between est_lines and the rule's limit (see SKILL.md).",
        },
        "headers": headers,
        "header_has_image": header_has_image,
        "images": images,
        "body_paragraphs": body_paras,
        "tables": tables,
    }
    with open(os.path.join(out, "structure.json"), "w", encoding="utf-8") as f:
        json.dump(structure, f, indent=2, ensure_ascii=False)

    lines = [p["text"] for p in body_paras]
    for t in tables:
        lines.append(f"\n=== {t['path']} ({t['n_cols']} columns) ===")
        for r in t["rows"]:
            tag = " [MERGED - single cell spanning the row]" if r["merged"] else ""
            lines.append(f"-- row {r['row']}{tag} --")
            for c in r["cells"]:
                lines.append(f"[col {c['col']}] (est_lines={c['est_lines']}) {c['text']}")
    with open(os.path.join(out, "text.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    a = ["=== HEADER ==="]
    if not headers:
        a.append("No header parts found -> icon MISSING")
    for h in headers:
        a.append(f"section {h['section']} {h['part']}: defined={h['defined']} "
                 f"images={h['images']} text={h['text'][:60]!r}")
    a.append(f"HEADER CONTAINS IMAGE: {'YES' if header_has_image else 'NO -> flag icon missing'}")
    a.append("\n=== IMAGES AND THEIR EXACT LOCATION ===")
    for i in images:
        a.append(f"{i['count']} image(s) at {i['location']}")
    if not images:
        a.append("(no images inside tables)")
    a.append(f"\n=== LINE-COUNT METHOD ===\n{LINE_METRIC}")
    a.append("\n=== TABLE SHAPES ===")
    for t in tables:
        a.append(f"{t['path']}: {t['n_rows']} rows x {t['n_cols']} cols  grid(tw)={t['grid_widths_tw']}")
        for r in t["rows"]:
            if r["merged"]:
                a.append(f"   row {r['row']}: MERGED into 1 cell (declared {r['declared_cols']} cols)")
    with open(os.path.join(out, "assets.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(a))

    print(f"OUTDIR={out}")


if __name__ == "__main__":
    main()
```
