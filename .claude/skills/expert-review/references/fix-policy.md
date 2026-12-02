# Fix policy

After the review, every verified item gets one **handling**. The aggregator proposes it in the report; the fixer applies it, and may only move an item down the list below (a fix that turns out to change meaning becomes a question), never up.

| Handling | When | What the fixer does |
|---|---|---|
| **Fix** | A mechanical slip whose fix can't change what any text or code means | Fixes it, and records it in `changes.md` |
| **Question** | Everything else that needs acting on: a bug, a risk, a gap, an inconsistency, a design problem, in the docs or in the code | Creates an open question with the item's options and recommendation, or enriches an existing one |
| **Report** | A Low item that isn't mechanical (style, naming, a small clarity point), and every proposed check | Nothing: it stays in the report for the user |

The severity doesn't decide the handling: a High item is never a fix, but a Low one can be anything.

## Fix: only what can't change meaning

- **Typos, spelling and grammar,** following the docs' language rules (US English).
- **Broken links and anchors,** when the right target is unambiguous.
- **Formatting** against the Markdown rules of `CLAUDE.md`: blank lines between blocks, a list that should be a list.
- **Stale bookkeeping:** an index or inventory missing an entry, a count or a "highest id used" out of date, a Builds on / Used by link that isn't mirrored.
- **Code: typos in comments and docstrings only.** Never an identifier, a string the program uses, a value, or anything that runs. A problem in what the code does is a question, never a fix.

Nothing else is fixed: no fact moved, no explanation rewritten, no file restructured.

## Question: one per theme, never a duplicate

- **Where:** engineering questions (`EQ-NNNN`, [docs/engineering/questions/](../../../../docs/engineering/questions/README.md)) for the code, the scripts, the cluster, the tooling and the engineering docs; research questions (`RQ-NNNN`, [docs/research/questions/](../../../../docs/research/questions/README.md)) for methods, data, evaluation and the research docs.
- **The template** of the questions README: the question, why it matters, the options with their consequences, the recommendation, the evidence (links to the cited locations), the next action. The options and the recommendation come from the report item; the question never presents one option as already chosen.
- **One question per theme:** items of the same run about the same problem, or that the user would settle together, become one question with one point each.
- **Never a duplicate.** Search the open questions first, including those created earlier in the same run. If one covers the problem:
  - the item adds nothing: leave the question alone; the item is *already tracked*;
  - the item adds a location, a case, a consequence or an option: add it, keeping the question's id, title and status, and record it as *updated*.
- **Ids:** the next id is the questions README's **highest id used** plus one; update that line and the index in the same step.

## Never

Whatever the handling, the fixer never:

- changes what code does, or edits a file under `tsmerge/`, `scripts/` or `tests/` except a typo in a comment or docstring;
- answers, closes, merges or deletes an open question;
- adds or changes a decision (`ED-`, `RD-`);
- edits `CLAUDE.md`, `CLAUDE.local.md`, `.env`, `uv.lock`, the guardrails (`.claude/settings*.json`, `.claude/hooks/`, `.claude/agents/`, `.githooks/`, `scripts/check.sh`) or anything under `outputs/` other than the run folder;
- renders diagrams or regenerates figures (it lists what needs it in `changes.md`; the orchestrator runs the commands);
- runs git commands that change the repository;
- invents a fact, a value or an answer.
