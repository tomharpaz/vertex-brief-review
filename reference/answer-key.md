# Golden test — Global Horizon sample brief (hand-built answer key)

> This is a **regression fixture**, not part of the skill's operative instructions. It exists so a
> maintainer can confirm the pipeline still works after a change, and so the assignment demo has a
> known-good baseline. Do **not** feed these expected findings into a review run — the skill must
> re-derive findings from whatever brief it is given. If you are reviewing a *different* brief, this
> file does not apply; build a fresh key by hand from that document.

This key was built **by hand from the document's OOXML + the extractor's `est_lines`**, independent
of any pipeline run — so it can actually grade the pipeline (a baseline produced by the pipeline and
fed back to itself would only measure self-agreement). Verified structural ground truth:

| Fact | Value |
|---|---|
| Header/footer parts | **None exist** → icon genuinely missing (correct flag) |
| Embedded images | 1 (`word/media/image1.jpeg`), in the attendee table's **Photo cell** → photo PRESENT |
| Main table | 1 table, 8 rows × 2 cols; rows 5–7 merged into single full-width cells |
| Sections 3–7 | Correctly inside the 2-column table — **do not flag the 2-column requirement** |
| Attendee table | Nested, **2 rows × 4 cols — correct shape** |
| "Previously met" cell | Empty (correct flag) |
| Messages bullets | **4** (within 3–5 → count is compliant) |
| Issues bullets | **5** (max 3 → violation) |

Line counts below are from the wrap simulator (real widths + 9pt font). The photo was assessed by
**vision**: a 315×238 in-focus professional business portrait → the headshot requirement is MET.

**Expected: 49 confident findings + 4 flagged for human review.** Report as
`caught X of 49 must-catch` plus which of the 4 human-review flags fired — not a single bare integer.

**Must-catch — 49 confident items** (grouped by output row):
- *Row 1 Title/Icon (3):* header icon missing; title has extra words "Annual Executive -"; "CORPORATION" all-caps.
- *Row 2 Client Name & Type (2):* no client type stated; over 1 line (est. 3 vs 1).
- *Row 3 Meeting Objective (1):* over 1 line (est. 3 vs 1; also vague / not action-oriented).
- *Row 4 Client Market(s) (1):* "United States of America" → US. *(NOT over 2 lines — est. 2, at the limit.)*
- *Row 5 Client Share (3):* "September" → Sep; "25" → 2025; overall share has no specific date.
- *Row 6 Our Current Business (1):* "seven year" → 7-yr deal.
- *Row 7 Key Facts (10):* Business Overview over 3 lines (est. 6); Competition double-space after "platforms.", "Payments United"→PU, "NewPay"→NP, over 3 lines (est. 5); Vertex Overview "Vertx"→Vertex, double-space after "activity.", missing cards-in-force + portfolio size, over 3 lines (est. 5); Notable Changes leftover "[Only If Applicable]" placeholder.
- *Row 8 Messages (12):* "on on" dup; "servises"; "autharization"; "festivl"; "atend"; multi-space after "vendor.", "focus.", "scale."; bullet 3 over 3 lines (est. 9); bullet 1 generic; bullet 2 bare label (no context/intent); bullet 4 generic relationship filler.
- *Row 9 Issues (11):* "Relatons"→Relations; multi-space after "merger."; "Payments United"→PU; "NewPay"→NP; more than 3 bullets (5); bullets 3, 4, 5 lack a suggested President response; bullets 1, 2 & 4 over 3 lines (est. 5, 4, 7 — all clear the limit on both the simulator and an independent eyeball estimate).
- *Row 10 Attendees (4):* missing Pronunciation; missing Preferred form of address; missing Email; "Previously met" cell empty.
- *Row 11 Vertex joiner (1):* "Oscar from accounting" — wrong format. *(Suggest the pattern `[Full Name], [Title, Team Name]` — never invent a name.)*

**The 4 expected `⚑ human-review` flags** (borderline data — surfaced, not asserted):
- *Client Share* — possibly over 2 lines (est. 3 vs limit 2, inside the ±1 band).
- *Issues bullet 5* — over 3 lines? The simulator says est. 3 (at the limit); an independent eyeball
  said 4. Two estimates straddle the limit → human review, not a hard finding.
- *Our Current Business* — deal **status** (active/pending/proposed) is not stated and "various
  pilots" is non-specific, though the products themselves are named. **Decision:** treat as
  human-review, not a hard flag — the rule's core ("specific products") is met, so asserting a
  violation would over-reach; the status gap is a real judgment worth a human glance.
- *Attendee photo* — vision reads it as a clear professional headshot, but it is low-resolution
  (315×238); a human may want to confirm print quality. (Presence itself is `Certain` and compliant.)

**Must-NOT-flag (a correct run does NOT report these):**
- "fifty two percent" spelled out — no rule governs percentage style (only `$100M` for dollars).
- "late 2019" in Our Current Business — only Client Share requires a specific date.
- Attendee photo "missing" — it is present in the Photo cell (and is a valid headshot on inspection).
- Sections 3–7 "not in a 2-column table" — they ARE (compliant).
- Attendee table "not 4 columns" — it IS 4 columns (compliant).
- Messages "more than 5 bullets" — it has 4 (compliant).
- Client Market(s) "over 2 lines" — the simulator computes exactly 2 (at the limit, not over).

If a run misses several must-catch items or trips any must-NOT-flag trap, the extraction, fan-out, or
eval loop is broken — investigate before shipping.
