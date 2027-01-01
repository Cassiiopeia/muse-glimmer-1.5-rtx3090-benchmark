# Muse Glimmer 1.5 on one RTX 3090: the best settings for real coding

**English** · [한국어](README.ko.md)

You have an RTX 3090 and want an AI model that codes on your own PC. This page tells you which files and settings to use, how fast it is, and what it can really build. Everything here was measured on one ordinary Windows PC in December 2026 and January 2027.

![Speed and accuracy](images/speed-and-accuracy.png)

⭐ **Did this save you a night of testing?** A star helps other RTX 3090 owners find it.

**[Open the interactive charts](https://cassiiopeia.github.io/muse-glimmer-1.5-rtx3090-benchmark/)**: speed, accuracy, watts, temperature, fan noise, context. · **[Every task and every run](docs/benchmark-details.md)**

## The short answer

| Your graphics card | Use this | Why |
|---|---|---|
| **RTX 3090 24GB, every day** | **turbo-win + INT4-Q4_K + 256K context, 250W** | Fastest by far, longest conversations, and the most graphics memory left for a normal Windows desktop |
| The same, but you want the Uncensored model | turbo-win + Q4 (Q4_K_M) + 256K context, 250W | A third slower; our choice until 1 January |
| RTX 3090, only the best test score counts | turbo-win + Q5 + 192K context | 52 of 52 checks on the first try, but the card is almost full |
| RTX 3090, but you want the common, well-tested program | llama.cpp + Q5 + 192K or 256K context | About a third slower, used by many more people |
| **Any other card** | **llama.cpp** | turbo-win is built for the RTX 3090, and we tested only that card in depth |

Settings that go with it: thinking effort `medium` with INT4 (`xhigh` with Q4 and Q5), power limit **250W**, DFlash-2 draft model, conversation memory (KV cache) compressed to `q8_0`, pictures limited with `--image-max-tokens 1024`.

> **Changed on 1 January: INT4-Q4_K is now our daily file.** It writes code about 50% faster than Q4 and made about as many mistakes on one hard program. [The comparison](#int4-q4-or-iq3_s)

> **Changed on 28 December after real use.** We first recommended Q5 at 280W, because it won the tests. In daily work two things went wrong:
>
> - **Q5 filled the card.** With 192K and pictures it ran out of graphics memory next to the Windows desktop, and reading fell to about 260 tok/s. Q5 only stayed fast with 128K.
> - **At 280W the card stopped answering twice in one evening** and the PC had to be restarted. Both times it had just reached 84 to 87°C; the second time it was reading a long conversation again. After we set 250W it ran about three hours of the same work without a failure.
>
> This is one PC and one evening, not a full test. [What we saw, with numbers](#what-we-used-every-day-in-december)

> **Every number here is from the RTX 3090.** We also tried an RTX 4080, but not deeply enough to publish numbers. For other cards see the [Muse Glimmer 1.5 benchmark matrix by lifeidle](https://github.com/lifeidle/muse-glimmer-1.5-30b-benchmarks), which inspired this page.

## INT4, Q4 or IQ3_S?

**INT4-Q4_K.** Three files of about the same model in turbo-win, all with 256K, one conversation at a time and 250W:

![Three model files](images/model-files.png)

| Average of two runs | INT4-Q4_K | Q4_K_M | IQ3_S |
|---|---:|---:|---:|
| Thinking and writing code | **154 tok/s** | 101 tok/s | 85 tok/s |
| The same after 25,600 tokens | **134 tok/s** | 89 tok/s | 79 tok/s |
| Changing a file | **824 tok/s** | 541 tok/s | 461 tok/s |
| Reading 25,600 tokens | **14.3 s** | 22.0 s | 22.7 s |

The smaller IQ3_S file was the slowest. Smaller does not mean faster.

Then one hard program: a spreadsheet engine with formulas, moving cells, undo and CSV, scored with 77 checks.

| Working alone | Passed of 77, each run | Time, each run |
|---|---|---|
| INT4-Q4_K, `low` | 73, 74, 71 | 76, 61, 73 s |
| **INT4-Q4_K, `medium`** | **75, 75, 75** | **141, 137, 180 s** |
| INT4-Q4_K, `xhigh` | 76, 74 | 326, 322 s |
| Q4_K_M, `xhigh` | 76, 74 | 350, 532 s |
| IQ3_S, `xhigh` | 75, 74 | 1,076, 815 s |

**Thinking longer did not pay off here.** With INT4, `xhigh` took twice as long as `medium` and passed about the same.

**Nor did two conversations.** One Muse planned and reviewed at `xhigh`, a second one wrote the code at `medium`:

| Lead and worker | Passed of 77, each run | Time, each run |
|---|---|---|
| INT4-Q4_K | 74, 75 | 511, 377 s |
| Q4_K_M | 76, 71 | 520, 800 s |
| IQ3_S | 75 | 1,638 s |

What this does and does not say:


- **The daily setting thinks less.** At the same `xhigh` INT4 was faster than Q4_K_M in both runs, by 7% to 40%. The rest of the time saved comes from `medium`.
- **Other programs were building on the PC** during some INT4 runs at `xhigh` and with a lead and a worker.
- **The INT4 file is another variant.** It is the Unbound version, Q4_K_M is the Uncensored version. We cannot tell how much comes from the file format and how much from the variant.
- **Two checks are unclear in the task text**, so read 75 as close to perfect.
- **One program, two or three runs.** A difference of one or two checks can be luck.

Q4 also kept five facts hidden in long texts of up to 242,000 tokens: 5 of 5 at every length. Reading that much for the first time took 282 s, the next question 0.2 s. We did not repeat this with INT4.

## What we used every day in December

**turbo-win, Q4, 256K context, `q8_0`, 250W, thinking effort `xhigh`.**

| turbo-win | Q4, 256K | Q5, 192K |
|---|---:|---:|
| Writing code | **156 tok/s** | 138 tok/s |
| Reasoning | **184 tok/s** | 166 tok/s |
| Reading a long text | **1,175 tok/s** | 1,121 tok/s |
| Graphics memory left | **2.4GB** | 0.3GB |
| Six hard coding tasks | not tested in turbo-win | **52 of 52** |

Those speeds and the free memory are from the speed test at 280W. With the picture reader loaded and Chrome and other programs open, Q4 had 1.6 to 2.1GB left. And this is one real evening of coding at **250W**, about three hours with 1,488 requests:

| | |
|---|---|
| Writing, middle value | 158 tok/s |
| Reading a conversation of 147,000 to 217,000 tokens again | 834 to 951 tok/s, about 2.5 to 4.5 minutes |
| Failures of the card | 0 (2 at 280W earlier the same evening) |

**What Q4 costs you:** it makes more small mistakes. In llama.cpp it passed 39 of 52 checks on the first try, Q5 49 to 51. So let it build and test its own work, and look at the result. If you want fewer mistakes and close other programs, take Q5.

**One more thing we saw:** after hours in the same conversation the model began to repeat one sentence instead of working. A new conversation with a short summary fixed it at once. Start a new one for every bigger task. We do not know if Q4 is the reason.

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

**Q4 for every day, Q5 for the fewest mistakes.** In this test Q5 clearly won: Q4 made more mistakes and lost more time fixing them. We still use Q4 daily, because it leaves room for 256K and for the Windows desktop. Note that Q4 ran in llama.cpp here, not in turbo-win.

| Six hard coding tasks | Right on the first try | Fixes needed | Total time |
|---|---:|---:|---:|
| **turbo-win, Q5, 192K** | **52 of 52 checks** | 0 | **17 min** |
| llama.cpp, Q5, 128K | 51 of 52 | 1 | 27 min |
| llama.cpp, Q5, 256K, compressed memory | 49 of 52 | 2 | 28 min |
| llama.cpp, Q4, 256K | 39 of 52 | 4 | 46 min |

Ten of the thirteen checks Q4 missed came from one missing bracket: the program did not start at all. Every setting passed all checks after at most two fixes.

For screens the two were close. Q4 was a little faster, Q5 got details such as units and weekdays right more often.

## How long can a conversation be?

**With Q4: 256K. With Q5: 128K while you use the PC, 192K if nothing else uses the card.** The trick is to compress the conversation memory.

![Context and memory](images/context-and-memory.png)

Without compression, 192K no longer fits and reading becomes three times slower. With `q8_0` it stays fast. Q5 at 256K leaves only about 0.5GB of graphics memory, Q4 at 256K in turbo-win about 2.4GB.

## How hard should it think?

![Thinking effort](images/thinking-effort.png)

Higher effort does not slow the writing down. The model just thinks longer. On our reasoning puzzle `low` was wrong 3 out of 3 times and `xhigh` right 3 out of 3 times, so we use `xhigh` with Q5 and Q4. With INT4 we use `medium`: on the spreadsheet above it was steady at 75 of 77, `low` was faster but missed more. For quick questions `low` is fine.

## Watts, heat and noise

| You want | Watts and fan | Temperature | Writing, no draft model |
|---|---|---:|---:|
| **Every day** | **250W, automatic fan (about 74%)** | up to 74°C in the test, 82°C once in daily use | 22 to 26 tok/s |
| Most speed, at your own risk | 280W, automatic fan | up to 86°C with long texts, about 74°C while writing | 28 tok/s |
| Quiet | 220W, fan 70% | 61°C | 21 tok/s |
| Quietest | 200W, fan 60% | 68°C | 16 tok/s |

**Take 250W.** At 280W our card stopped answering twice, each time seconds after 84 to 87°C. Heat is the likely reason, but we cannot rule out the power cables. 280W finished a long text only 13% sooner. DFlash-2 and turbo-win multiply these speeds. More than 280W gave almost nothing. All tables: [docs/power-and-hardware.md](docs/power-and-hardware.md)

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

## A plugin you can install

What Muse got wrong in daily use and what stops it, in [one skill](skills/muse-local/SKILL.md). One command adds the skill and the harness:

```bash
# Pi
pi install git:github.com/Cassiiopeia/muse-glimmer-1.5-rtx3090-benchmark

# omp
omp plugin install github:Cassiiopeia/muse-glimmer-1.5-rtx3090-benchmark
```

| What Muse does wrong | What stops it |
|---|---|
| Keeps running tools when you ask something | Has to answer first |
| Holds on to a build or a `sleep` | Long jobs run beside the chat and wake it |
| Repeats itself | Is cut off and sent to the next step |
| Stops before the job is finished | Adds `/goal` to Pi (omp has its own) |
| Says done when it is not | A fresh Muse conversation reviews it |

Checked three times in Pi with INT4-Q4_K at `medium`: a 90-second build held the conversation for 90 seconds without the plugin and 0 seconds with it. Whether the code gets better is not measured.

Remove it: `pi remove` or `omp plugin uninstall muse-local`. Other tools: copy the folder `skills/muse-local` into their skills folder (the harness runs only in Pi and omp). Payments, logins and deleting stay with a person.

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

RTX 3090 24GB (tests at 280W, daily use at 250W), Ryzen 7 5800X3D, 24GB RAM, 850W power supply, Windows 11. All parts, and speed and heat from 220W to 300W: [docs/power-and-hardware.md](docs/power-and-hardware.md). Model: Muse Glimmer 1.5 30B Uncensored (Q5_K_M and Q4_K_M). Coding tool: omp. Highest card temperature: 86°C while reading long texts, about 74°C while writing.

## Common questions

**What is the best local LLM setup for coding on an RTX 3090?** For daily use: Muse Glimmer 1.5 30B as Q4_K_M in turbo-win with 256K context at 250W. It wrote code at 156 tokens per second in the speed test and leaves about 2.4GB of graphics memory. The best test score had Q5_K_M with 192K: 52 of 52 checks on the first try at 138 tokens per second.

**How many tokens per second does an RTX 3090 reach?** With this 30B model 29 without a draft model, 95 with DFlash-2 in llama.cpp and 138 with DFlash-2 in turbo-win, writing code with Q5 at 280W. With Q4 in turbo-win: 156.

**Is Q4 enough?** For daily use yes, if the model tests its own work. Q5 was right on the first try more often and finished our six tasks sooner in llama.cpp: 27 against 46 minutes.

**250W or 280W?** 250W. At 280W our card stopped answering twice, at 84 and 87°C. At 250W it has not happened so far.

**Does a compressed KV cache (`q8_0`) hurt?** We saw no clear loss: 49 of 52 checks against 51 of 52, and the same reading speed at twice the context.

**How much context fits into 24GB?** With Q4 and `q8_0` in turbo-win: 256K with about 2.4GB to spare. With Q5: 192K if little else uses the card, 128K while you use the PC.

**RTX 4090, 5090 or another card?** Use llama.cpp. We have no deep results for them. [Yours would help](CONTRIBUTING.md).

## Add your own result

You have another card or found better settings? [Fill in the form](../../issues/new?template=share-your-result.yml), no Git needed. One speed number with your exact settings already helps. Details: [CONTRIBUTING.md](CONTRIBUTING.md)

## ⭐ One click that helps

These tests ran for a whole night so that yours do not have to. If the settings work for you, please leave a star. If they do not, [tell us](../../issues), that helps just as much.

## Thanks

[turbo-win](https://github.com/ApatheticMioz/glimmer-turbo-win) · [llama.cpp](https://github.com/ggml-org/llama.cpp) · [lifeidle's benchmark matrix](https://github.com/lifeidle/muse-glimmer-1.5-30b-benchmarks) · [AtomicChat's model files](https://huggingface.co/AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF)

Text, tests and charts: [MIT](LICENSE). The model and the programs have their own licences.
