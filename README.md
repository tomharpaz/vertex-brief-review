# Vertex brief-review

Reviews a client meeting briefing against the Vertex template and returns the required feedback table.

## What this does

You give it a client meeting briefing (a Word document) and it checks the whole thing against the Vertex template — formatting and grammar, plus every section requirement. It returns the required three-column table: brief section, formatting and grammar feedback, brief section feedback. There is one row per template section, in template order; missing sections are flagged, and sections that are fine say "No issues found."

## How it works

In plain terms:

- **Where it can run code, it reads the whole document, not just the words** — the header, the tables, each section, and the images. That matters because some template rules are about the document itself (is there a header icon, is the attendee photo present, is a section within its line limit), which you can't judge from the text alone.
- **It checks every section against the Vertex rules** — the formatting and grammar rules, and the specific requirement for each section — and it only enforces rules that are actually written down, so it doesn't invent things to flag.
- **It writes the table** — quoting the exact problem so it's quick to fix, saying "No issues found" where a section is clean, and flagging anything genuinely borderline for a person to confirm instead of guessing.
- **It adapts to the tool it runs in.** In assistants that can run several agents at once (like Claude Code) it does a deeper, multi-pass review that double-checks its own findings; in others it runs the same review in a single pass. Either way, the rules and the output table are identical.

The full ruleset and step-by-step process are in **[SKILL.md](SKILL.md)**.

## How to use it

The same skill works across Claude, ChatGPT, Copilot, Gemini, and other assistants. Capability depends on the environment — see below.

1. **Get the skill.** Download the `.zip` from the [Releases page](https://github.com/tomharpaz/vertex-brief-review/releases) (easiest), or download this repository.
2. **Add it to your assistant.** Upload the folder as a skill, or paste the contents of **[SKILL.md](SKILL.md)** into the assistant's instructions.
3. **Review a briefing.** Attach the Word document and type `/brief-review`, or just say "review this brief." The table comes back.

## What it can and can't check

Some template rules are about the Word file itself, not its text — the header icon, the attendee photo, table column counts, and section line limits.

- Where the assistant can run code (Claude Code, Claude.ai with the code tool), it runs `scripts/extract_brief.py` and checks all of these. This needs `pip install python-docx`.
- Where it can't (pasting `SKILL.md` into an assistant with no code execution), those rules come back as "Cannot verify — requires human check" rather than a guess. Everything else — spelling, grammar, abbreviation conventions, and all the section content rules — works the same either way.

Line counts are always estimates and are labelled as such.

## See it in action

To see what it produces before trying it, open **[examples/sample-output.md](examples/sample-output.md)** — the full review it generated on a sample briefing, with no setup needed.

---

Built with [Claude](https://claude.ai).
