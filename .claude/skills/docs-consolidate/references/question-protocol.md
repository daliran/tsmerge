# Question protocol

How real issues reach the user during the run, and how the agents continue once they are answered. The aim: settle each issue while the work is going on, not at the end.

## The agent

When an agent meets a real issue ([policy](policy.md#real-issues)):

1. **Don't guess.** Leave the affected text as it is.
2. **Record the question** in `questions/<agent>.md`, appending one block per question:

   ```markdown
   ## <agent>-nn · <short title>

   - **Kind:** Conflict | Unclear current text | Dead reference | Missing fact for a view | Docs seem to answer <question id> | Plan doubt
   - **Waiting:** <the files and sections left untouched until the answer>

   **Context:** the situation, in a few sentences, so the user understands it without opening the files.

   **What the docs say:** each side, quoted, with `path:line` or a file and heading.

   **Why it matters:** what a reader would understand differently with each reading.

   **Options:**

   - **A (recommended):** what the docs would say after it, and why this one.
   - **B:** what the docs would say after it.
   ```

3. **Carry on** with everything that doesn't depend on the answer.
4. **Save progress** in `progress/<agent>.md`: what is done, what waits on which question, what is left.
5. **Pause:** when nothing else can be done without an answer, reply `paused`, followed by the question titles, one line each. Don't wait for an answer inside the turn.

An agent asks only what blocks it. It never asks about gaps, improvements or style.

## The coordinator

After every phase in which an agent paused:

1. **Wait** until every running agent has replied `done` or `paused`.
2. **Collect** the new questions from `questions/*.md`. When two agents raised the same issue, ask it once and send the answer to both.
3. **Ask the user one question at a time:**
   - in the message: the context, what each side says, with links; why it matters; what each option would change in the docs;
   - then the multiple-choice prompt: the question in one full sentence, one option per answer, the recommended option first and marked "(Recommended)", each option's description saying what it means.
4. **Record the answer** in `answers.md`:

   ```markdown
   ## <agent>-nn · <short title>

   - **Answer:** <the option chosen, or the user's own words>
   - **Becomes:** text fix | change to decision <id> | new decision <id> | question <id> cleared into <decision id or doc> | new question <id>
   - **Sent to:** <agents>
   ```

   What it becomes, following the decisions and questions READMEs:
   - **Text fix:** the answer confirms what a decision or a home already says; the other place is aligned.
   - **Change to a decision:** the answer changes or settles part of an existing decision; a real change of choice gets a dated **Changes** line.
   - **New decision:** the answer settles something no decision covers. Allocate the next id (the README's "highest id used" plus one).
   - **Question cleared:** the answer goes into a decision or the doc it belongs to; the question file and its index row are deleted; its id stays reserved.
   - **New question:** the user can't answer now. Allocate the next id; the agent creates it, with options and a recommendation, and leaves the affected text as it is, citing it.
5. **Resume** each paused agent with `SendMessage`: its answers, the allocated ids, and "continue from your progress file". Then wait again. Repeat until no agent is paused.
6. **Update the bookkeeping in `run.md`:** the agents' status, the highest ids used.

If the user wants to stop during a question round, stop: report what was done, and say the repository may be inconsistent until the changes are reverted, or a new run, from scratch, finishes the work.

## When an agent can't be resumed

If `SendMessage` isn't available, or the agent can't be reached, spawn a new agent with the same prompt plus: "A previous agent started this work. Read progress/<agent>.md, questions/<agent>.md and the answers addressed to it in answers.md, then continue from where it stopped." It keeps the same agent name, so its files stay in one place.
