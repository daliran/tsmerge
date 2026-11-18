# Style

How consolidated text is written. The reader is a person new to the project or to the field: a student who knows machine learning, a supervisor, or the author months later. They should follow the docs like a well-told explanation, not like a list of clauses to decode.

`CLAUDE.md`'s writing rules come first: US English, acronyms spelled out at first use in every document, readable Markdown, describe the present. This guide adds how to make the text easy to follow.

## Context before facts

Every file, section and decision first tells the reader **where they are and why it matters**, then gives the facts.

- **A file** opens with what it is about and why a reader needs it; a knowledge doc, with its one-sentence summary and its Builds on / Used by lines.
- **A section** opens with a sentence that sets the scene: what this topic is, and how it connects to what the reader has just read.
- **A rule or a choice** is easier to accept with its reason near it. Where the reason isn't obvious, give it in a few words, or link the decision that holds it.
- **A decision's Problem** tells the situation and what went wrong or was missing, before the Decision says what was chosen.
- **An open question** explains the situation and what the docs say today before it asks, then gives its options and a recommendation.

## Easy to read

- **Simple first.** Explain the idea in plain words, then the formula or the detail. One step at a time; an example where it helps, if the docs or a source give one.
- **Short paragraphs, one idea each.** Split long sections with headings.
- **Lists and tables where they help.** Steps, options, conditions and comparisons read better as lists and tables; reasoning reads better as prose.
- **Light on ids.** Cite a decision or question where a reader would want to follow it, at the end of the sentence, not several in a row.
- **Smooth transitions.** Link sections with a sentence that says how they connect.
- **Concrete.** Name who does what: "the guard blocks the call", not "the call is blocked".

## Always

- **Present tense, as the truth.** No "will", "currently", "for now", "was", "moved from".
- **No process wording.** Nothing about reviews, rounds, who raised what, or how a text changed. A decision's **Changes** lines are the only place for change.
- **No filler.** No "note that", "it is important to", "as mentioned above".
- **Same word, same thing.** Use the glossary's term every time; never alternate synonyms for variety.
- **Link instead of repeat.** When another file holds a fact, say it in a few words and link.
- **Figures carry structure.** Where something is easier to see than to read, show the figure and let the text explain it.
- **No invented examples.** Use only examples the docs or their sources give.
