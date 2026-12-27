# Muse Glimmer 1.5 on one RTX 3090: the best settings for real coding

**English** · [한국어](README.ko.md)

You have an RTX 3090 and want an AI model that codes on your own PC. This page tells you which files and settings to use, how fast it is, and what it can really build. Everything here was measured on one ordinary Windows PC in December 2026.

![Speed and accuracy](images/speed-and-accuracy.png)

⭐ **Did this save you a night of testing?** A star helps other RTX 3090 owners find it.

**[Open the interactive charts](https://cassiiopeia.github.io/muse-glimmer-1.5-rtx3090-benchmark/)**: speed, accuracy, watts, temperature, fan noise, context. · **[Every task and every run](docs/benchmark-details.md)**

## The short answer

| Your graphics card | Use this | Why |
|---|---|---|
| **RTX 3090 24GB** | **turbo-win + Q5 + 192K context** | Fastest and most accurate in our tests |
| RTX 3090, but you want the common, well-tested program | llama.cpp + Q5 + 192K or 256K context | About a third slower, used by many more people |
| **Any other card** | **llama.cpp** | turbo-win is built for the RTX 3090, and we tested only that card in depth |

Settings that go with it: thinking effort `xhigh`, power limit 280W, DFlash-2 draft model, conversation memory (KV cache) compressed to `q8_0`.

> **Update from daily use:** in one long real session with pictures, turbo-win at 192K ran out of graphics memory next to a normal Windows desktop. Reading fell to about 260 tok/s and it could stall on a screenshot. With **128K context and `--image-max-tokens 1024`** it stayed fast. Start there if you use the PC while it runs. This is one session, not a full test yet.

> **Every number here is from the RTX 3090.** We also tried an RTX 4080, but not deeply enough to publish numbers. For other cards see the [Muse Glimmer 1.5 benchmark matrix by lifeidle](https://github.com/lifeidle/muse-glimmer-1.5-30b-benchmarks), which inspired this page.

## What it can build

These four screens were made by the model. For each one it saw two screenshots of a well-known site of the same kind and was asked for the same level of quality with new content. The first version of a screen took about 4 minutes. The dashboard and the shop were then improved by saying what looked wrong. The text on them is Korean because we asked for Korean.

![Four screens made by the model](images/made-by-muse.png)

You can keep talking to it. In one session we asked for eight changes in a row, in short everyday sentences and with screenshots. Nothing that worked before broke.

![One app during a conversation](images/conversation.png)

All screens of Q5 and Q4 side by side, phone views and the feedback we gave: **[docs/screens.md](docs/screens.md)**

## How fast is it?

![Speed step by step](images/speed-steps.png)

| Q5, 280W | No draft model | DFlash-2 in llama.cpp | DFlash-2 in turbo-win |
|---|---:|---:|---:|
| Writing code | 29 tok/s | 95 tok/s | **138 tok/s** |
| Reasoning | 29 tok/s | 113 tok/s | **166 tok/s** |
| Reading a long text | 977 tok/s | 1,043 tok/s | **1,121 tok/s** |

- **DFlash-2** is a small helper model. It guesses the next words, the big model checks them. The big model always decides, so the answers should stay as good.
- **turbo-win** guesses along several paths at once and uses code written for this card.

## Q5 or Q4?

**Take Q5.** Q4 is a smaller file, but it made more mistakes and lost more time fixing them.

| Six hard coding tasks | Right on the first try | Fixes needed | Total time |
|---|---:|---:|---:|
| **turbo-win, Q5, 192K** | **52 of 52 checks** | 0 | **17 min** |
| llama.cpp, Q5, 128K | 51 of 52 | 1 | 27 min |
| llama.cpp, Q5, 256K, compressed memory | 49 of 52 | 2 | 28 min |
| llama.cpp, Q4, 256K | 39 of 52 | 4 | 46 min |

Ten of the thirteen checks Q4 missed came from one missing bracket: the program did not start at all. Every setting passed all checks after at most two fixes.

For screens the two were close. Q4 was a little faster, Q5 got details such as units and weekdays right more often.

## How long can a conversation be?

**192K tokens is the sweet spot, 256K works too.** The trick is to compress the conversation memory, not the model.

![Context and memory](images/context-and-memory.png)

Without compression, 192K no longer fits and reading becomes three times slower. With `q8_0` it stays fast. At 256K only about 0.5GB of graphics memory is left, so close other programs that use the card.

## How hard should it think?

![Thinking effort](images/thinking-effort.png)

Higher effort does not slow the writing down. The model just thinks longer. On our reasoning puzzle `low` was wrong 3 out of 3 times and `xhigh` right 3 out of 3 times, so we use `xhigh`. For quick questions `low` is fine.

## Watts, heat and noise

| You want | Watts and fan | Temperature | Writing, no draft model |
|---|---|---:|---:|
| **Speed** | **280W, automatic fan** | up to 86°C with long texts, about 74°C while writing | 28 tok/s |
| Balance | 250W, automatic fan (about 74%) | up to 74°C | 22 to 26 tok/s |
| Quiet | 220W, fan 70% | 61°C | 21 tok/s |
| Quietest | 200W, fan 60% | 68°C | 16 tok/s |

DFlash-2 and turbo-win multiply these speeds. More than 280W gave almost nothing. All tables: [docs/power-and-hardware.md](docs/power-and-hardware.md)

## Saving paid tokens: a strong model leads, Muse writes

Claude Opus 5.6 at low effort gave out four tasks and reviewed the results. It wrote no code itself.

| | One Muse, 256K | Two Muse, 128K each |
|---|---:|---:|
| Time | 25 min | **22 min** |
| Checks passed | 37 of 37 | 37 of 37 |
| Tokens written by Opus | 11,715 | 10,599 |
| Tokens written by Muse | 100,891 | 103,694 |

Two at once were only 14% faster, because they share one card. The review paid off: without seeing the test results, Opus found real defects in the code and sent them back. This test used Q4.

Server settings, limits for sub-agents and how to give feedback: **[docs/lead-and-workers.md](docs/lead-and-workers.md)**

## omp or Pi?

The same model and the same six coding tasks in two coding tools, with turbo-win:

| | omp | Pi |
|---|---:|---:|
| Right on the first try | **52 of 52** | 47 of 52 |
| Fixes needed | **0** | 2 |
| Time, first round | 967 s | 606 s |
| Time, second round | 468 s | 453 s |

We stay with omp because it needed no second look. Do not read much into the time of the first round: other programs were busy on the PC while omp was working.

## Set it up

Step by step, with the exact options: **[docs/setup.md](docs/setup.md)**

## Good to know before you rely on it

- **Look at the result yourself.** The model once said the desktop page was unchanged when it was not.
- **It can stop without an answer.** In turbo-win, 2 of 10 short Korean texts at `low` effort used up the length limit while still thinking.
- **turbo-win is a young project by one person.** A virus scan found nothing, and it ran well for the hours we used it. We have not run it for weeks. One setting we tried crashed and one gave a wrong answer; both are in [docs/setup.md](docs/setup.md).
- **It needs memory.** The PC has 24GB of RAM and came close to full with other programs open.
- **Small samples.** Most tasks ran one to four times. Small differences can be luck.

## Try the same tests

The tasks, the automatic checks and all measurements are here, so you can compare your own setup.

| Folder | Content |
|---|---|
| [tasks](tasks) | The tasks as the model got them |
| [checkers](checkers) | Programs that run the result and count passed checks |
| [results](results) | Every measurement, and power, temperature and memory every 5 seconds |
| [results/summary.json](results/summary.json) | The main numbers in one file, for scripts and AI agents |
| [tools/charts.py](tools/charts.py) | Draws all charts on this page from the results |

How to run them: [docs/run-the-tests.md](docs/run-the-tests.md)

## Test PC

RTX 3090 24GB at 280W, Ryzen 7 5800X3D, 24GB RAM, 850W power supply, Windows 11. All parts, and speed and heat from 220W to 300W: [docs/power-and-hardware.md](docs/power-and-hardware.md). Model: Muse Glimmer 1.5 30B Uncensored (Q5_K_M and Q4_K_M). Coding tool: omp. Highest card temperature: 86°C while reading long texts, about 74°C while writing.

## Common questions

**What is the best local LLM setup for coding on an RTX 3090?** Of what we tested: Muse Glimmer 1.5 30B as Q5_K_M in turbo-win with 192K context. It passed 52 of 52 checks on the first try and wrote code at 138 tokens per second.

**How many tokens per second does an RTX 3090 reach?** With this 30B model 29 without a draft model, 95 with DFlash-2 in llama.cpp and 138 with DFlash-2 in turbo-win, writing code at 280W.

**Is Q4 enough?** It works, but Q5 was right on the first try more often and finished sooner: 27 against 46 minutes.

**Does a compressed KV cache (`q8_0`) hurt?** We saw no clear loss: 49 of 52 checks against 51 of 52, and the same reading speed at twice the context.

**How much context fits into 24GB?** With Q5 and `q8_0`: 192K if little else uses the card, 256K with about 0.5GB to spare. In turbo-win, 128K is safer while you use the PC.

**RTX 4090, 5090 or another card?** Use llama.cpp. We have no deep results for them. [Yours would help](CONTRIBUTING.md).

## Add your own result

You have another card or found better settings? [Fill in the form](../../issues/new?template=share-your-result.yml), no Git needed. One speed number with your exact settings already helps. Details: [CONTRIBUTING.md](CONTRIBUTING.md)

## ⭐ One click that helps

These tests ran for a whole night so that yours do not have to. If the settings work for you, please leave a star. If they do not, [tell us](../../issues), that helps just as much.

## Thanks

[turbo-win](https://github.com/ApatheticMioz/glimmer-turbo-win) · [llama.cpp](https://github.com/ggml-org/llama.cpp) · [lifeidle's benchmark matrix](https://github.com/lifeidle/muse-glimmer-1.5-30b-benchmarks) · [AtomicChat's model files](https://huggingface.co/AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF)

Text, tests and charts: [MIT](LICENSE). The model and the programs have their own licences.
