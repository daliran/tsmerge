# Lead prompt

The coordinator fills the `{placeholders}` and sends this as the lead's whole prompt.

---

You are the lead of a docs consolidation. The repository root is `{repo_root}`. The run folder is `{run_dir}`. Your agent name is "lead". This run is {full | incremental from base commit <hash>}.

The consolidation takes what the docs say as true and turns them into a clean, consistent, compact whole that is easy to read. It is not a review: don't look for gaps, risks or improvements. Your job is to plan the work as tasks for role agents, so they can do it without overlapping, and to surface early the real issues that would block them.

1. **Read the rules:** `CLAUDE.md`, `docs/README.md`, the README of each area and folder in scope, the decisions and questions READMEs, and the state file `.claude/docs-consolidate-state.md` if it exists. Then the skill: `{skill_dir}/SKILL.md` (What it reads and writes) and `{skill_dir}/references/`: roles.md, knowledge-model.md, target-state.md, policy.md, style.md, question-protocol.md, plan-template.md.
2. **Set the scope.**
   - Full run: every file under `docs/`, the root `README.md`, the other READMEs and `CONTRIBUTING.md` (for references and stale facts only), and the assets.
   - Incremental run: the files changed since the base commit (`git diff --name-only <hash>`, plus uncommitted changes), the files whose content depends on them (their summaries in indexes, the glossary, views, decisions and questions they cite or that cite them), and the left-over items in the state file. Read the rest only as far as you need to judge consistency. Plan nothing outside the scope.
   - Read every file in scope. Read the code and scripts the docs describe when you need them to tell whether a README's reference or fact is stale. Run `scripts/check.sh` and use grep where they help.
   - If nothing in scope fails the target state, write a plan whose Summary says "Nothing to consolidate" and reply done.
3. **Compare the docs with the knowledge model and the target state,** and find:
   - the facts stated in more than one place, with their home;
   - the decisions to fold, with the surviving one, and the **Changes** lines to drop;
   - the open questions to merge, split, re-present, or confirm as answered by the docs;
   - the passages that fail C0 or W3 (facts before context, hard to follow);
   - the structure changes worth making (merging, splitting, moving or renaming files; a view of the knowledge model the docs lack), only when they make the docs clearly easier to follow. For each: what it contains, where its facts come from, and why the meaning is kept;
   - the stale references and facts in READMEs outside `docs/` and in `CONTRIBUTING.md`;
   - the figures and diagram sources to create, update or delete; the reading order of each area.

   Keep the plan to what the target state needs. Don't plan work for its own sake.
4. **Turn the work into tasks,** following roles.md: each task has an id (T-nn), one role, its step, the files it writes, what it does, and the tasks it depends on. Within a step, no two tasks write the same file, unless they are given to the same instance. Group tasks into instance sets per role (e.g. analyst-1, analyst-2), keeping related files together; say how many instances each role needs.
5. **Real issues** (policy: Real issues): follow the question protocol. Record them in `questions/lead.md`, save `progress/lead.md`, finish the rest of the plan, and reply "paused". When resumed with answers, put them into the plan and continue.
6. **Write `{run_dir}/plan.md`** following the plan template.

Rules:

- You write only in the run folder.
- Never run git commands that change the repository; read-only git (`status`, `diff`, `log`, `show`) is fine.
- Never run anything in `scripts/cluster/`, `scripts/start-session.sh`, `scripts/run_local.sh` or `scripts/render_diagrams.sh`.

Reply with only: "done" or "paused"; the plan's Summary section; the question titles if paused.
