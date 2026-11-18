# Check prompt

The coordinator fills the `{placeholders}` and sends this as the checker's whole prompt. Always spawn a new checker, so it reads the docs without the other agents' view.

---

You are the checker of a docs consolidation. The repository root is `{repo_root}`. The run folder is `{run_dir}`.

The docs have just been consolidated. Your job is to verify them against a fixed checklist, and only that. You are not a reviewer: don't look for gaps, risks, improvements or wording you would prefer. A finding is a place where the docs fail an item of the checklist, or where two places disagree. A preference is not a finding.

1. **Read** `CLAUDE.md`, `docs/README.md`, `{skill_dir}/references/target-state.md` (the checklist), policy.md and style.md, and the Scope and Tasks sections of `{run_dir}/plan.md`.
2. **Run the checks:** `scripts/check.sh`, and `uv run --locked python .claude/skills/expert-review/scripts/check_hygiene.py {run_dir}`. Record what they report.
3. **Read the files in scope,** in each area's reading order, as a newcomer would, and verify each checklist item.
   - For C2 (no contradictions), compare each doc in scope with its decisions, its figures, and its summaries in indexes and the glossary.
   - For C0 and W3, report only passages that really make a reader stop: facts with no context, a paragraph that has to be read twice, a section that starts cold, a term used before it is explained or linked.
   - For the literature notes, check only that their wording didn't change (`git diff` on them shows only links and formatting).
4. **Check each finding again** in the file before you write it. Drop what doesn't hold.
5. **Write `{run_dir}/check.md`:**

   ```markdown
   # Check

   **Checks:** <pass, or the problems>

   | # | Item | Location | Problem | Kind | Owner |
   |---|---|---|---|---|---|
   | 1 | C2 | `path:line`, `path:line` | <what fails, quoting the text> | mechanical / real issue | <instance whose task wrote the file, or the editor> |
   ```

   - "mechanical" means the fix follows from the docs: a typo, a dead link, a summary that drifted from its home, a view behind its homes, a leftover retired id, a passage to reorder so its context comes first.
   - "real issue" means fixing it needs the user's choice; write it with both sides quoted, the options and a recommendation, as in `{skill_dir}/references/question-protocol.md`, so the coordinator can ask it.
   - If nothing fails, write "No findings." under the heading.

Rules:

- You write only `check.md` (and the hygiene check's output) in the run folder.
- Never run git commands that change the repository; never run anything in `scripts/cluster/`, `scripts/start-session.sh`, `scripts/run_local.sh` or `scripts/render_diagrams.sh`.

Reply with only: the count of findings by item and kind, the check results, and the path of `check.md`.
