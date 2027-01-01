---
name: muse-local
description: "Get good work out of a local Muse Glimmer 1.5 in pi, omp or as a worker under a paid model: pick settings, give orders it can finish, catch its usual mistakes, and install a small harness that stops them. Use when the user runs Muse or another local coding model and asks how to set it up, why it loops, stops, waits or says done when it is not, or wants a strong model to lead and the local one to write."
---

# Muse on your own PC

Everything here comes from daily use and tests on one RTX 3090. Numbers and how they were measured: the [benchmark](https://github.com/Cassiiopeia/muse-glimmer-1.5-rtx3090-benchmark).

## 1. Settings

Ask for the graphics card first. RTX 3090: INT4-Q4_K, 256K, turbo-win, 250W, thinking `medium`. Any other card: llama.cpp and a smaller file. Exact options: `docs/setup.md` in the benchmark. Do not change the power limit without asking.

## 2. What it is good and bad at

| | |
|---|---|
| Good | New programs and screens from a clear text, following skills, short Korean instructions |
| Weak | Bugs in existing code: 4 to 6 of 11 real ones at the first try |
| Never trust | "Done". Also after a failed fix it reported success |

## 3. Orders that work

- One small step. Name the file, the result and how to check it.
- It failed twice at the same place: give the exact lines to put in.
- Say what to do. A bare "do not" is often ignored.
- Give it a program that checks the work, and let that decide, not its report.
- A bug: find the cause first (the `systematic-debugging` skill of superpowers), then change code.
- Something bigger: a short design text and a GitHub issue with pass marks first.
- A new conversation for each big job. After hours in one it began to repeat itself.

## 4. Mistakes it makes, and what stops them

| Mistake | What stops it |
|---|---|
| Keeps running tools when you ask something | `answer-first.ts` |
| Sits in `sleep` or a long build | `background.ts`: refuses long waits, runs long jobs beside the chat and wakes it |
| Writes the same passage again and again | `loop.ts` cuts it and sends it on |
| Stops before the job is finished | `goal.ts`: `/goal <job>` in pi. omp has its own |
| Photographs the whole desktop, kills its own server | `guard.ts` |
| Measures yesterday's build, hides the real error, breaks another caller | A second look, see 5 |

Install, with this skill, from the next conversation on:

- pi: `pi install git:github.com/Cassiiopeia/muse-glimmer-1.5-rtx3090-benchmark`
- omp: `omp plugin install github:Cassiiopeia/muse-glimmer-1.5-rtx3090-benchmark`
- From a local copy: `python harness/install.py`, remove with `--remove`. Use one way, not both.

These are habits, not a safe: payment, logins, deleting and releases stay with a person.

## 5. A second look without paid tokens

A fresh conversation of the same model found 3 of 4 planted mistakes in 89 seconds.

`python scripts/review.py --said "<what the user asked>" --provider <yours> --model <yours>`

It reads the uncommitted changes, or one commit with `--commit <hash>`. Open every line it names before changing anything. A report without findings proves nothing; the real run does.

## 6. A strong model leads, Muse writes

Worth it when paid tokens are short. In our test the leader wrote about 11,000 tokens, Muse about 100,000, and all 37 checks passed after 4 to 5 tasks were sent back.

- One card, one worker. A second one made the whole job only 14% faster.
- The leader writes no code. It reads the result, runs the check and returns file, line, what happens, what should happen. At most twice, then a stronger model takes the task.
- Orders, ledger and review steps can come from [projectops](https://github.com/Cassiiopeia/projectops) (`pro-orchestra`). More: `docs/lead-and-workers.md` in the benchmark.
