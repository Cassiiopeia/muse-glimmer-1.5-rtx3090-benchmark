# A strong model leads, Muse does the work

For everyone who has a paid model with limited tokens and a graphics card at home. The paid model plans and reviews, the local model writes the code.

## What we measured

Claude Opus 5.6 at low effort got four independent tasks: six bugs, a spreadsheet engine, a small database and a todo page. It was not allowed to write code. It did not see the test results. Muse ran as Q4 in llama.cpp.

| | One worker, 256K | Two workers, 128K each |
|---|---:|---:|
| Time for everything | 1,503 s | **1,297 s** (-14%) |
| Checks passed | 37 of 37 | 37 of 37 |
| Tasks sent back | 5 | 4 |
| Speed of one worker | 74 tok/s | 48 tok/s |
| Tokens written by Opus | 11,715 | 10,599 |
| Tokens written by Muse | 100,891 | 103,694 |
| Opus cost at API prices | $0.98 | $0.75 |

Two requests at the same moment give 117 tok/s together instead of 107. That is why a second worker helps only a little, and why we would not start more than two on one card. We did not test three.

**The review was worth it.** Reading the code, Opus found rounding errors in money, a formula that hung the program, a database file that could open with only part of its keys, and clicks that got lost while editing.

## Settings that worked

| Setting | One worker | Two workers |
|---|---|---|
| Server | `-c 262144 -np 1` | `-c 262144 -np 2 --no-kv-unified` |
| Context the tool should assume | 262144 | **131072** each |
| Shorten the conversation at | 222000 | 110000 |
| Thinking effort of the worker | `xhigh` | `xhigh` |
| Tools of the worker | read, write, edit | the same |

- **Limit the workers per computer, not per project.** There is one card. A project or a leader may only lower the limit.
- **Never stop a running worker to make room.** Let the next task wait, or give it to another model.
- **Mind the sub-agents of your coding tool.** omp may start up to 32 at once. On a server with one slot they simply queue. Its limit counts for all models, so lowering it also slows down your cloud models.
- **Two different models do not fit** into 24GB together. Use one model with two slots.

## How to lead

1. One task, one folder, one worker. Name the file it has to deliver.
2. Write a short order that points to the task text instead of repeating it.
3. Read the result against the task. Do not trust the report.
4. Send back exact points: file, what happens, what should happen. At most twice.
5. If it still fails, give the task to a stronger model.
6. Let a program, not a model, decide when it is done: tests for code, a screenshot for screens.

An order that worked:

```text
Read TASK.md and create sheet.py so that it meets every requirement.
```

A useful review comment looks like this:

```text
insert_row: formulas in other cells still point to the old row. Example: A1 "=B2",
insert a row at 1, A2 must become "=B3". Cycles hidden behind an error are not reported.
```

## Skills and instructions

Many tools offer "skills", instruction files that the model should open by itself. We sent 15 short everyday requests that did not name a skill.

| Setup | Right skill opened |
|---|---:|
| omp with old skills, one set missing | 23 of 26 |
| omp with current skills | **26 of 26** |
| The same plus an extra "check the skills first" instruction | 26 of 26 |
| omp at `low` effort | 12 of 13 |
| Pi, `xhigh` and `low` | 13 of 13 each |

Keep the skills up to date first. The extra instruction changed nothing. All of this was in fresh conversations, long ones are untested.
