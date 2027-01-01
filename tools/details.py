"""Write docs/benchmark-details.md: every task, every check and every single run. python tools/details.py"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
rows = lambda name: [json.loads(line) for line in open(ROOT / "results" / f"{name}.jsonl", encoding="utf-8")]
CODING, SCREENS, TALK, TEAM, SKILLS = map(rows, ("coding", "screens", "conversation", "lead_and_workers", "skills"))
LLAMA, TURBO, PLAIN, PICTURES, KOREAN = map(rows, ("speed_llamacpp", "speed_turbowin", "effort_and_power_no_draft", "pictures", "korean_text"))
SETUPS = {"Turbo-Q5-192k-q8": "turbo-win, Q5, 192K, q8", "Q5-128k": "llama.cpp, Q5, 128K, f16", "Q5-256k-q8": "llama.cpp, Q5, 256K, q8", "Q4-256k": "llama.cpp, Q4, 256K, f16"}
out = []
add = out.append


def table(head, lines):
    add("| " + " | ".join(head) + " |")
    add("|" + "---|" * len(head))
    for line in lines:
        add("| " + " | ".join(str(cell).replace("|", "\\|").replace("\n", " ") for cell in line) + " |")
    add("")


def runs(source, task):
    """One line per try: what passed, what it cost, what went wrong"""
    lines = []
    for cfg, name in SETUPS.items():
        for r in sorted((r for r in source if r.get("cfg") == cfg and r.get("task") == task), key=lambda r: (r.get("rep", 1), r["round"])):
            fails = "; ".join(f"{k}: {v[:150]}" for k, v in list(r.get("fails", {}).items())[:3])
            more = len(r.get("fails", {})) - 3
            lines.append((name, r.get("rep", 1), "first try" if r["round"] == 0 else f"fix {r['round']}", f"{r['passed']}/{r['total']}", f"{r['sec']} s", f"{r['tokens']:,}",
                          r["gen_tps"], f"{r['temp_max']:.0f}°C", (fails + (f"; and {more} more" if more > 0 else "")) or "-"))
    table(("Setup", "Run", "Try", "Passed", "Time", "Tokens written", "tok/s", "Peak temp.", "What failed"), lines)


def checks(items):
    table(("Check", "What must be true"), items)


add("""# Benchmark details: every task, every check, every run

This page is for people who want to know exactly what was tested. The short version is in the [README](../README.md).

It is written by [tools/details.py](../tools/details.py) from the files in [results](../results), so no run is left out, also not the bad ones.

**On this page**

1. [How a run works](#1-how-a-run-works)
2. [Coding task 1: six hidden bugs](#2-coding-task-1-six-hidden-bugs)
3. [Coding task 2: a spreadsheet engine](#3-coding-task-2-a-spreadsheet-engine)
4. [Coding task 3: a crash-safe database](#4-coding-task-3-a-crash-safe-database)
5. [Screen task 1: a todo app](#5-screen-task-1-a-todo-app)
6. [Screen task 2: a booking page in a given style](#6-screen-task-2-a-booking-page-in-a-given-style)
7. [Screen task 3: rebuild a screen from two screenshots](#7-screen-task-3-rebuild-a-screen-from-two-screenshots)
8. [Screen tasks 4 to 7: at the level of a well-known site](#8-screen-tasks-4-to-7-at-the-level-of-a-well-known-site)
9. [Conversation: eight requests in a row](#9-conversation-eight-requests-in-a-row)
10. [Feedback by a leading model](#10-feedback-by-a-leading-model)
11. [A paid model leads, Muse writes](#11-a-paid-model-leads-muse-writes)
12. [Speed tests](#12-speed-tests)
13. [Thinking effort and power](#13-thinking-effort-and-power)
14. [Reading pictures](#14-reading-pictures)
15. [Opening the right skill](#15-opening-the-right-skill)
16. [Korean text and broken characters](#16-korean-text-and-broken-characters)
17. [Mistakes we made while testing](#17-mistakes-we-made-while-testing)
18. [Three model files at 250W](#18-three-model-files-at-250w)

## 1. How a run works

1. The model gets an empty folder with `TASK.md` and, for some tasks, existing files or screenshots.
2. It works through omp with three tools: read, write and edit. **It cannot run its code**, so it has to think it through.
3. When it says it is done, a checker it has never seen runs the result.
4. If something failed, the model gets the list of failed requirements and may fix them. At most two fixes.
5. Time is the full wait of a person: reading, thinking, writing. Thinking effort `xhigh`, 280W, DFlash-2.

"First try" matters most in daily work, because every fix costs you a look and a wait. "After fixes" shows whether the model gets there at all.
""")

add("""## 2. Coding task 1: six hidden bugs

Six small modules, each with one complaint from a user. The model must find the cause, fix only that, and keep everything else. [Task](../tasks/bugs.md), [files](../tasks/bugs)
""")
checks([("B1", "Cache: products in constant use stay, expired ones free their place"), ("B2", "Money: the parts of a refund add up exactly, also for huge and negative amounts"),
        ("B3", "Rate limit: a client that keeps retrying is let in again after a minute"), ("B4", "Build order: no false cycle, and the same answer for the same data"),
        ("B5", "Table import: quotes, line breaks inside a cell and empty last cells"), ("B6", "Invoice: another currency shows new amounts, notes do not leak into other invoices")])
runs(CODING, "bugs")
add("""**What we learned.** B2 was missed in four of eight first tries. The model divided with ordinary decimal numbers, which lose digits above about 16 places. With amounts of that size nobody notices in normal use, a reviewer or an exact test does.
""")
add("""## 3. Coding task 2: a spreadsheet engine

Write a module that works like a small Excel: formulas, ranges, `IF`, errors, cycles, copying with `$`, inserting rows. The hardest task for the model to plan. [Task](../tasks/sheet.md)
""")
checks([("S1", "Cell names, numbers, texts, clearing a cell"), ("S2", "Order of operations, also `-2^2` = -4 and `2^3^2` = 512"), ("S3", "References always show current values"),
        ("S4", "`SUM`, `MIN`, `MAX`, `COUNT` with ranges in any direction"), ("S5", "Comparisons, and `IF` that ignores errors in the branch it does not take"), ("S6", "The right error text, the leftmost error wins"),
        ("S7", "Cycles are found and repaired when broken"), ("S8", "Copying moves references, `$` keeps them, leaving the sheet gives `#REF!`"), ("S9", "Inserting a row updates every formula"),
        ("S10", "A chain of 3,000 formulas in under 2 seconds, and a doubling chain of 60")])
runs(CODING, "sheet")
add("""**What we learned.** In one run Q4 left out a single bracket in a search pattern. The file did not load, so all ten checks failed, and the first fix did not find it either. The whole run took 21 minutes instead of 7 to 9.
""")
add("""## 4. Coding task 3: a crash-safe database

A key-value store in one file that survives being cut off at any byte. The checker really cuts the file at every position and opens it again. [Task](../tasks/kv.md)
""")
checks([("K1", "Basic reading, writing, deleting, sorted keys"), ("K2", "Changing a list after saving does not change the store"), ("K3", "Nested transactions, undo of the inner one only"),
        ("K4", "Written data is there for a second program at once, open transactions are not"), ("K5", "Cut off at any byte: opens, and shows a state that really existed"), ("K6", "Writing goes on after such a cut"),
        ("K7", "A changed byte in the last record is noticed"), ("K8", "Entries expire, also after reopening"), ("K9", "Snapshots stay as they were"), ("K10", "Compacting shrinks the file and loses nothing")])
runs(CODING, "kv")
add("""**What we learned.** Every setup solved this in every run on the first try. A precise task text helps more than a bigger model file.

### All three coding tasks together
""")
lines = []
for cfg, name in SETUPS.items():
    z = [r for r in CODING if r["cfg"] == cfg]
    first = [r for r in z if r["round"] == 0]
    lines.append((name, f"{sum(r['passed'] for r in first)}/{sum(r['total'] for r in first)}", len(z) - len(first), f"{sum(r['sec'] for r in z) / 60:.0f} min", f"{sum(r['tokens'] for r in z):,}"))
table(("Setup", "First try", "Fixes", "Total time", "Tokens written"), lines)

add("""## 5. Screen task 1: a todo app

One page with adding, editing, filters, drag and drop, undo and saving. No picture is given, the look is up to the model. [Task](../tasks/todo.md)
""")
checks([("R1 to R5", "Adding, the list, filters, the counter, editing with Enter and Escape"), ("R6", "Drag and drop puts a task where it was dropped"), ("R7", "Everything is still there after reloading"),
        ("R8", "Ctrl+Z brings a deleted task back to its place"), ("R9", "Sorting while a filter is on loses no hidden task"), ("R10", "Text is shown as text, never run as HTML"), ("R11", "No sideways scrolling on a phone")])
runs(SCREENS, "ui")
add("""**What we learned.** Q4 broke five working features while fixing R9 and needed a second fix. Q5 forgot the phone width at first in both llama.cpp setups. The owner of the PC compared the pages and found the Q5 one clearly nicer. [Pictures](screens.md#without-a-reference)
""")
add("""## 6. Screen task 2: a booking page in a given style

The model gets the code of an existing page of an "expenses" app and builds a booking page for a pottery studio that looks as if the same designer made it. [Task](../tasks/booking/TASK.md)
""")
checks([("U1", "Title, width and outer spacing as in the reference"), ("U2, U3", "Three class cards and at least six times, one of them sold out, usable with the keyboard"), ("U4, U5", "One to four people, total price always right"),
        ("U6", "Booking works only after choosing a time and shows a confirmation"), ("U7", "Only the colours of the reference"), ("U8", "Only its type sizes, spacing in steps of 4 pixels"), ("U9", "Phone: one column, big enough buttons"), ("U10", "Clean code: no leftovers, no inline styles")])
runs(SCREENS, "uiref")
add("""## 7. Screen task 3: rebuild a screen from two screenshots

The model sees a desktop and a phone screenshot of the [Gemini agent page](https://gemini.google.com/feature/agent?hl=ko) and rebuilds it with another product name. The checker compares the place of every text with the original, in pixels. [Task](../tasks/agent-page.md). The screenshots are not included here.
""")
checks([("G1", "All texts are there"), ("G2", "Average distance from the original place at most 12 pixels"), ("G3", "Same type sizes"), ("G4", "Sidebar, login and main button: size, colour, shape"), ("G5", "The soft blue glow in the right place, no visible edge"),
        ("G6", "At least 12 icons in one line style"), ("G7", "The sidebar folds and unfolds"), ("G8", "The start button opens a working chat view"), ("G9", "The phone version, average distance at most 16 pixels, with a drawer menu"), ("G10", "Clean code, keyboard focus, respect for reduced motion")])
runs(SCREENS, "gem")
add("""**What we learned.** Small distances are the hard part. The mood, the icons and the behaviour were right almost at once, the exact places took two fixes. Results of the same model differ a lot from run to run.
""")
add("""## 8. Screen tasks 4 to 7: at the level of a well-known site

Two screenshots of a good site as the measure of quality, but our own product, name and content. [Landing page](../tasks/site-landing.md), [dashboard](../tasks/site-dash.md), [shop](../tasks/site-shop.md), [documentation](../tasks/site-docs.md)
""")
checks([("X1 to X3, landing", "Headline, a believable app preview with clickable tasks, phone menu"), ("X1 to X3, dashboard", "Four number cards, a chart that changes with 7, 30 and 90 days, a table with live search"),
        ("X1 to X3, shop", "Sideways product row, adding to the cart, a cart with the right total"), ("X1 to X3, documentation", "Menu with the current page, code in three languages with a copy button, phone menu"),
        ("X4", "No sideways scrolling, desktop and phone"), ("X5", "Clean code, keyboard focus, no emoji, no outside files")])
for task, title in (("landing", "Landing page"), ("dash", "Dashboard"), ("shop", "Shop"), ("docs", "Documentation")):
    add(f"### {title}\n")
    runs(SCREENS, task)
add("""Two of these failures were mistakes of our checker, not of the model: it could not read prices written as `₩39,000` (Q5 shop) and compared the wrong line of a task (Q4 landing page). Checked again with the corrected checker, both first tries pass 6 of 6. The table shows the runs as they happened.

Pictures and what a person sees in them: [screens.md](screens.md)
""")

add("""## 9. Conversation: eight requests in a row

One session about an expense app. Every message is sent as written, in the casual Korean of a real user. After each one a checker tests everything that worked so far.
""")
SAID = {1: ("지출 기록하는 웹앱 하나 만들어줘 추가하고 지우고 이번달 합계 보이게", "Make me a web app for my expenses, add, delete, show this month's total"), 2: ("음 근데 너무 밋밋한데? 이런 느낌으로 해줘봐", "Hmm, too plain? Make it feel like this (screenshot)"),
        3: ("카테고리별로 보는것도 넣어줘 그래프도 있으면 좋겠는데", "Add categories, a chart would be nice too"), 4: ("핸드폰으로 보면 이렇게 나오는데 좀 이상한거 없나", "This is how it looks on my phone, anything off? (screenshot)"),
        5: ("근데 삭제하면 합계가 안맞는거같은데?", "The total seems wrong after deleting? (a trap: it was right)"), 6: ("새로고침하면 날아가면 안되지, 버튼 색은 아까 그 사진 파란색으로", "It must survive a reload, and use the blue from that picture"),
        7: ("입력하는 부분은 맨처음 모양으로 되돌려줘 나머지는 건드리지말고", "Put the first version of the input back, touch nothing else"), 8: ("지금까지 한거 issue.md 로 정리해줘 표로", "Write it all up in issue.md, with a table")}
lines = []
for step, (ko, en) in SAID.items():
    pick = lambda cfg: next(r for r in TALK if r.get("task") == "talk" and r.get("cfg") == cfg and r.get("step") == step)
    a, b = pick("Q5-128k"), pick("Q4-256k")
    lines.append((step, f"{ko}<br>*{en}*", f"{a['sec']} s, {a['passed']}/{a['total']}", f"{b['sec']} s, {b['passed']}/{b['total']}"))
table(("Step", "Message", "Q5", "Q4"), lines)
add("""Times include reading the two screenshots on the processor, about 75 seconds per model.

- **Bug found by Q5 on its own:** entries made between midnight and 9 in the morning got the date of the day before, because the date was stored in universal time.
- **Bug found by Q4 on its own:** saving kept only the current month and deleted older entries.
- **The trap in step 5:** both looked, said that deleting is right, and named a case in which the numbers can look wrong: a category filter that was not applied to the total.
- **Where a person was needed:** Q4 made the inputs far too big in step 4 and called it fixed. All checks passed. Only the picture shows it.

## 10. Feedback by a leading model

Claude looked at finished pages from section 8 and wrote feedback like a customer. The times are for one message.
""")
table(("Page", "Setup", "Round", "Time", "Checks"), [(r["site"], SETUPS[r["cfg"]], r["round"], f"{r['sec']} s", f"{r['passed']}/{r['total']}") for r in TALK if r.get("task") == "lead" and "site" in r] or
      [("dashboard, shop", SETUPS[r["cfg"]], r["round"], f"{r['sec']} s", f"{r['passed']}/{r['total']}") for r in TALK if r.get("task") == "lead"])
add("""The messages, translated, and pictures of each round: [screens.md](screens.md#two-rounds-of-feedback-from-a-leading-model)

## 11. A paid model leads, Muse writes

Claude Opus 5.6 at low effort handed out the three coding tasks and the todo app, read the results and sent them back when it found a defect. It never saw a check result. Every job of the workers:
""")
for team in (r for r in TEAM if r["task"] == "team"):
    add(f"**{'One worker, 256K' if team['workers'] == 1 else 'Two workers, 128K each'}:** {team['passed']} of {team['total']} checks, {team['sec']:,} seconds\n")
    table(("Job", "Round", "Started at", "Time", "Tokens written"), [(j["task"], j["n"], f"{j['at']} s", f"{j['sec']} s", f"{j['tokens']:,}") for j in sorted(team["jobs"], key=lambda j: j["at"])])
table(("Same question at the same moment", "Each", "Together"), [(f"{r['at_once']} at once, server with {r['slots']} slot(s)", " and ".join(f"{x} tok/s" for x in r["each_tps"]), f"{r['sum_tps']} tok/s") for r in TEAM if r["task"] == "pure"])
add("""More about leading: [lead-and-workers.md](lead-and-workers.md)

### omp or Pi

The same model in turbo-win, Q5, 192K, and the same tasks in two coding tools:
""")
OTHER = {"omp-turbo": "omp", "pi-turbo": "Pi"}
table(("Task", "Tool", "Run", "Try", "Passed", "Time", "Tokens written", "What failed"), [(r["task"], OTHER[r["cfg"]], r["rep"], "first try" if r["round"] == 0 else f"fix {r['round']}", f"{r['passed']}/{r['total']}", f"{r['sec']} s", f"{r['tokens']:,}", "; ".join(f"{k}: {v[:120]}" for k, v in list(r["fails"].items())[:3]) or "-") for r in sorted(rows("omp_and_pi"), key=lambda r: (r["task"], r["rep"], r["cfg"], r["round"]))])
add("""## 12. Speed tests

Three questions, straight to the server without a coding tool:

- **code:** write a calendar module with conflicts, weekly events and undo, checked by 7 tests. [Task](../tasks/calendar.md)
- **grid:** a counting puzzle with one right answer. How many black and white colourings of a 4 by 4 grid have no 2 by 2 block of one colour?
- **long:** read 85,000 tokens, find five hidden numbers, then write a 500 word story. At `low` effort.
""")
NAMES = {"L5 llama.cpp Q5 192k q8": "llama.cpp, Q5, 192K, q8", "T5 turbo Q5 192k q8": "turbo-win, Q5, 192K, q8", "T5b turbo Q5 192k q4_1": "turbo-win, Q5, 192K, q4_1", "T4 turbo Q4 256k q8": "turbo-win, Q4, 256K, q8",
         "A llama.cpp f16": "llama.cpp, Q4, 256K, f16", "C turbo q4_1+q8_0": "turbo-win, Q4, 256K, q4_1", "Q5+DFlash 128k": "llama.cpp, Q5, 128K, f16", "Q5+DFlash 192k": "llama.cpp, Q5, 192K, f16", "Q4+DFlash 256k": "llama.cpp, Q4, 256K, f16",
         "Q4 256k": "llama.cpp, Q4, 256K, no draft model", "Q5 256k": "llama.cpp, Q5, 256K, no draft model", "Q5+DFlash 192k q8": "llama.cpp, Q5, 192K, q8", "Q5+DFlash 256k q8": "llama.cpp, Q5, 256K, q8"}
lines = []
for r in LLAMA + TURBO:
    if r.get("test") not in ("code", "grid", "long"):
        continue
    result = f"{r['passed']}/7" if r["test"] == "code" else ("right" if r.get("correct") else "wrong") if r["test"] == "grid" else f"{r.get('found')}/5"
    hit = f"{100 * r['accepted'] / r['draft']:.0f}%" if r.get("draft") else "-"
    lines.append((NAMES.get(r["name"], r["name"]), r["test"], result, r["gen_tps"], f"{r['read_tps']:,}", f"{r['sec']} s", f"{r['gen']:,}", hit, f"{r['free']:,.0f}"))
table(("Setup", "Test", "Result", "Write tok/s", "Read tok/s", "Time", "Tokens written", "Guesses that were right", "Free memory, MiB"), sorted(lines, key=lambda x: (x[1], -x[3])))
add("""- Read speed counts only for **long**. The other questions are too short to measure it, and repeated questions come from the cache.
- 0/5 for Q5 without a draft model: the answer reached the length limit before it was finished.
- "Guesses that were right" is the share of words of the small draft model that the big model accepted.

## 13. Thinking effort and power

Q5, 256K, no draft model, the grid puzzle once per level:
""")
table(("Effort", "Answer", "Time", "Tokens written", "tok/s"), [(r["effort"], "right" if r["correct"] else "wrong", f"{r['sec']} s", f"{r['gen']:,}", r["gen_tps"]) for r in PLAIN if r.get("part") == "effort"])
add("Together with earlier runs the count is `low` 0 of 3, `medium` 1 of 1, `high` 1 of 1, `xhigh` 3 of 3. On eleven real bugs from daily work `xhigh` was **not** better than `low`, only slower. It pays off when a task needs many steps.\n")
table(("Context", "Power limit", "Read tok/s", "Write tok/s", "Time", "Peak temp.", "Average fan"), [(f"{r['ctx'] // 1024}K", f"{r['cap']}W", r["read_tps"], r["gen_tps"], f"{r['sec']} s", f"{r['temp_max']:.0f}°C", f"{r['fan_avg']}%") for r in PLAIN if r.get("part") == "context"])
add("""## 14. Reading pictures

The model writes down every text of a screenshot. "Found" is the number of texts it copied exactly.
""")
table(("Picture reader", "Picture", "Time", "Of that, writing", "Found", "Free memory, MiB"), [(r["cfg"], "desktop, 1440x900" if r["pic"].startswith("d") else "phone, 390x844", f"{r['sec']} s", f"{r['gen_sec']} s", f"{r['found']}/{r['of']}", f"{r['free_after']:,.0f}") for r in PICTURES if "pic" in r and "gen_sec" in r] or
      [(r["cfg"], "desktop, 1440x900" if r["pic"].startswith("d") else "phone, 390x844", f"{r['sec']} s", "", f"{r['found']}/{r['of']}", "") for r in PICTURES if "pic" in r])
add("""## 15. Opening the right skill

Fifteen short requests that do not name a skill, sent to a fresh session. The model may only read. A hit means that it opened the right instruction file by itself; for the last two requests a hit means that it opened none.
""")
arms = sorted({r["arm"] for r in SKILLS})
LABEL = {"A": "omp, old skills", "B": "omp, current skills", "C": "omp, current + extra instruction", "D": "omp, `low`", "E": "Pi, `xhigh`", "F": "Pi, `low`"}
asked = list(dict.fromkeys(r["q"] for r in SKILLS))
table(["Request", "Expected"] + [LABEL[a[0]] for a in arms], [[q, ", ".join(next(r for r in SKILLS if r["q"] == q)["want"]) or "none"] + [f"{sum(bool(r['hit']) for r in SKILLS if r['q'] == q and r['arm'] == a)}/{sum(r['q'] == q and r['arm'] == a for r in SKILLS)}" for a in arms] for q in asked])
add("""## 16. Korean text and broken characters

turbo-win once broke a character in a Korean text with many emoji, so we asked for ten more, streamed word by word, at `low` effort and with a limit of 3,000 tokens.
""")
table(("Text", "Broken characters", "Characters", "Emoji", "Ended"), [(r["rep"], r["broken"], r["chars"], r["emoji"], "normally" if r["finish"] == "stop" else "at the length limit, no text") for r in KOREAN])
add("""No broken character in ten texts and none in the code it wrote. Two texts never came, because the model was still thinking when it hit the limit. We do not know yet whether llama.cpp does the same: there we made only a few such texts, and all came out fine.

## 17. Mistakes we made while testing

- **A checker compared the wrong button.** Task 7 first said a text was 640 pixels off. We fixed the checker and started that test again from zero.
- **Two more checker mistakes** are described in section 8.
- **The length limit was too low.** In the coding tasks and the first two screen tasks one answer could have 16,384 tokens at most, and some long ones were cut. Later tests used 32,768. All setups had the same limit in the same task, so they stay comparable.
- **Other programs ran at the same time** on the PC. That affects the processor, mostly the time for reading pictures there, much less the graphics card.
- **Few runs.** One to four per task. Treat differences of a few percent as noise.
""")
add("""## 18. Three model files at 250W

Measured on 1 January 2027 with turbo-win, 256K, `q8_0`, DFlash-2 and one PC. INT4-Q4_K is the Unbound variant, the other two are Uncensored. Speed first, every run. "Slots" is how many conversations the server was ready for; only one was running.
""")
table(("File", "Slots", "Test", "Time", "Tokens read", "Read tok/s", "Tokens written", "Write tok/s", "Guesses that were right"), [(r["file"], r["slots"], r["test"], f"{r['ms']:,} ms", f"{r['read']:,}", f"{r['read_tok_s']:,}", f"{r['out']:,}", r["write_tok_s"], f"{100 * r['hit']:.0f}%") for r in sorted(rows("model_files_speed"), key=lambda r: (r["test"], r["slots"], r["file"]))])
add("""Two programs, built in Pi from an empty folder. Here the model **could run its code**. [Spreadsheet](../tasks/spreadsheet-hard.md), 77 checks, and a [small database](../tasks/small-database.md), 35 checks. Both task texts are Korean. "Lead and worker" means two conversations of the same model: one plans and reviews, one writes. Two of the 77 checks test something the text does not say clearly.
""")
table(("File", "Program", "Who", "Thinking", "Run", "Passed", "Time", "Tokens written", "Tool errors", "Review rounds"), [(r["file"], r["task"], "alone" if r["mode"] == "solo" else "lead and worker", ", ".join(r["thinking"].values()), r["run"], f"{r['passed']}/{r['total']}", f"{r['ms']:,} ms", f"{r['tokens_written']:,}", r["tool_errors"], r["review_rounds"]) for r in rows("spreadsheet_and_database")])
add("""Five facts hidden in a long text, then a second question in the same conversation, Q4_K_M:
""")
table(("Tokens", "First reading", "Read tok/s", "Facts found", "Reading for the next question"), [(f"{r['prompt_tokens']:,}", f"{r['first_read_ms']:,} ms", f"{r['read_tok_s']:,}", r["recall"], f"{r['next_read_ms']} ms") for r in rows("context_recall_q4")])
(ROOT / "docs" / "benchmark-details.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
print(len("\n".join(out)), "characters")
