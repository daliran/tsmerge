# Code conventions

How the Python code of this repository is written. Formatting and lint rules aren't repeated here: ruff applies them ([checks](../../CONTRIBUTING.md#checks-before-committing)). How the experiment code is organized is in [experiment code](experiment-code.md).

## Style

- **Plain functions first.** A class only when several values belong together, as a dataclass.
- **Short files that read from top to bottom.** A program's `main()` shows its steps in order.
- **Type hints** on every function's arguments and result.
- **A docstring** at the top of every file: what it does, why it exists, and how to run it if it is a program. Functions get one when the name doesn't say everything.
- **Comments say why,** not what.
- **Fail early.** A wrong setting, a missing file or an input from another dataset stops the program with a message that says what to do.

## Names

The code uses the words of the research docs, so a reader can go from one to the other:

| In the docs | In the code |
|---|---|
| original model | `base` |
| base segment, data dump | `base`, `dump` |
| validation tail, test tail, test block | `val`, `test`, `test_block` |
| task vector | `task_vector` |
| total strength $\alpha$, recency factor $\gamma$ | `strength`, `recency` |
| cut | `cut`: 100, 90 or 80 |

Datasets are named `etth1`, `etth2`, `weather`, `exchange`, `traffic`, `psm`, `smd-3-11` (one name per machine) and `swat`, as in `tsmerge/datasets.py`.

## Settings

- **Every setting is a field of the program's `Config` dataclass,** and so a command-line option and a line of `config.json`. `tsmerge/hello.py` shows how.
- **No hidden settings:** a number that changes a result is never written in the middle of the code.
- **Settings of the protocol** (window lengths, segment sizes, grids) are constants at the top of the module that uses them, with the same values as the [protocol](../research/method/protocol/README.md).
- **Tuned settings** live in `tsmerge/settings/<dataset>.json`, one file per dataset, committed. It holds one set of values per variant, `window_norm_on` and `window_norm_off`, so tuning one never changes the other. Each set names the Tune runs its values come from. Later runs read it and copy the values into their `config.json`.

## Randomness

- The training seed and the evaluation seed are separate ([config.json](runs.md#configjson-what-the-run-computed-with)).
- A function that draws random numbers receives its generator as an argument.

## Tests

- **One test file per module,** `tests/test_<module>.py`.
- **A test's name is a sentence** that says what must hold: `test_a_changed_file_is_refused`.
- **Small made-up data,** with results that can be checked by hand. No internet, no GPU (graphics processing unit).
- **A test that needs the real datasets** is skipped where they aren't downloaded.
- **A bug gets a test** that fails without the fix.

What must be tested is listed in [experiment code](experiment-code.md#tests).
