# Benchmark details: every task, every check, every run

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

## 2. Coding task 1: six hidden bugs

Six small modules, each with one complaint from a user. The model must find the cause, fix only that, and keep everything else. [Task](../tasks/bugs.md), [files](../tasks/bugs)

| Check | What must be true |
|---|---|
| B1 | Cache: products in constant use stay, expired ones free their place |
| B2 | Money: the parts of a refund add up exactly, also for huge and negative amounts |
| B3 | Rate limit: a client that keeps retrying is let in again after a minute |
| B4 | Build order: no false cycle, and the same answer for the same data |
| B5 | Table import: quotes, line breaks inside a cell and empty last cells |
| B6 | Invoice: another currency shows new amounts, notes do not leak into other invoices |

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| turbo-win, Q5, 192K, q8 | 1 | first try | 6/6 | 102 s | 9,999 | 111.2 | 78°C | - |
| turbo-win, Q5, 192K, q8 | 2 | first try | 6/6 | 104 s | 10,790 | 112.5 | 76°C | - |
| llama.cpp, Q5, 128K, f16 | 1 | first try | 6/6 | 148 s | 10,051 | 73.7 | 76°C | - |
| llama.cpp, Q5, 128K, f16 | 2 | first try | 5/6 | 177 s | 11,615 | 68.6 | 77°C | B2: sum of split(-80264650772304800613,[0, 1]): got '-80264650772304805888', expected '-80264650772304800613' |
| llama.cpp, Q5, 128K, f16 | 2 | fix 1 | 6/6 | 36 s | 2,259 | 73.2 | 74°C | - |
| llama.cpp, Q5, 256K, q8 | 1 | first try | 4/6 | 156 s | 10,394 | 70.8 | 76°C | B2: sum of split(-80264650772304800613,[0, 1]): got '-80264650772304805888', expected '-80264650772304800613'; B6: sum of lines at rate 2196798: got '1383', expected '1377' |
| llama.cpp, Q5, 256K, q8 | 1 | fix 1 | 6/6 | 110 s | 7,252 | 69.6 | 74°C | - |
| llama.cpp, Q5, 256K, q8 | 2 | first try | 6/6 | 155 s | 10,315 | 69.7 | 76°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 5/6 | 206 s | 13,627 | 69.9 | 77°C | B2: sum of split(-80264650772304800613,[0, 1]): got '-80264650772304805888', expected '-80264650772304800613' |
| llama.cpp, Q4, 256K, f16 | 1 | fix 1 | 6/6 | 33 s | 2,134 | 78.1 | 74°C | - |
| llama.cpp, Q4, 256K, f16 | 2 | first try | 4/6 | 246 s | 16,285 | 68.9 | 77°C | B2: sum of split(-80264650772304800613,[0, 1]): got '-80264650772304805888', expected '-80264650772304800613'; B5: '"a\r\nb"\r\n': got "[['a\\nb']]", expected "[['a\\r\\nb']]" |
| llama.cpp, Q4, 256K, f16 | 2 | fix 1 | 6/6 | 46 s | 2,841 | 71.3 | 76°C | - |

**What we learned.** B2 was missed in four of eight first tries. The model divided with ordinary decimal numbers, which lose digits above about 16 places. With amounts of that size nobody notices in normal use, a reviewer or an exact test does.

## 3. Coding task 2: a spreadsheet engine

Write a module that works like a small Excel: formulas, ranges, `IF`, errors, cycles, copying with `$`, inserting rows. The hardest task for the model to plan. [Task](../tasks/sheet.md)

| Check | What must be true |
|---|---|
| S1 | Cell names, numbers, texts, clearing a cell |
| S2 | Order of operations, also `-2^2` = -4 and `2^3^2` = 512 |
| S3 | References always show current values |
| S4 | `SUM`, `MIN`, `MAX`, `COUNT` with ranges in any direction |
| S5 | Comparisons, and `IF` that ignores errors in the branch it does not take |
| S6 | The right error text, the leftmost error wins |
| S7 | Cycles are found and repaired when broken |
| S8 | Copying moves references, `$` keeps them, leaving the sheet gives `#REF!` |
| S9 | Inserting a row updates every formula |
| S10 | A chain of 3,000 formulas in under 2 seconds, and a doubling chain of 60 |

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| turbo-win, Q5, 192K, q8 | 1 | first try | 10/10 | 275 s | 26,403 | 97.9 | 74°C | - |
| turbo-win, Q5, 192K, q8 | 2 | first try | 10/10 | 281 s | 26,718 | 96.8 | 75°C | - |
| llama.cpp, Q5, 128K, f16 | 1 | first try | 10/10 | 419 s | 25,995 | 62.5 | 74°C | - |
| llama.cpp, Q5, 128K, f16 | 2 | first try | 10/10 | 443 s | 26,586 | 61.7 | 82°C | - |
| llama.cpp, Q5, 256K, q8 | 1 | first try | 9/10 | 440 s | 26,953 | 61.8 | 74°C | S8: range off sheet: got '#ERROR!', expected '#REF!' |
| llama.cpp, Q5, 256K, q8 | 1 | fix 1 | 10/10 | 43 s | 2,257 | 66.7 | 76°C | - |
| llama.cpp, Q5, 256K, q8 | 2 | first try | 10/10 | 446 s | 27,174 | 62.6 | 81°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 10/10 | 551 s | 33,026 | 60.5 | 75°C | - |
| llama.cpp, Q4, 256K, f16 | 2 | first try | 0/10 | 486 s | 30,665 | 63.6 | 75°C | S1: the module could not be loaded, crashed or ran too long; S2: the module could not be loaded, crashed or ran too long; S3: the module could not be loaded, crashed or ran too long; and 7 more |
| llama.cpp, Q4, 256K, f16 | 2 | fix 1 | 0/10 | 526 s | 31,895 | 63.4 | 81°C | S1: the module could not be loaded, crashed or ran too long; S2: the module could not be loaded, crashed or ran too long; S3: the module could not be loaded, crashed or ran too long; and 7 more |
| llama.cpp, Q4, 256K, f16 | 2 | fix 2 | 10/10 | 256 s | 14,505 | 59.0 | 75°C | - |

**What we learned.** In one run Q4 left out a single bracket in a search pattern. The file did not load, so all ten checks failed, and the first fix did not find it either. The whole run took 21 minutes instead of 7 to 9.

## 4. Coding task 3: a crash-safe database

A key-value store in one file that survives being cut off at any byte. The checker really cuts the file at every position and opens it again. [Task](../tasks/kv.md)

| Check | What must be true |
|---|---|
| K1 | Basic reading, writing, deleting, sorted keys |
| K2 | Changing a list after saving does not change the store |
| K3 | Nested transactions, undo of the inner one only |
| K4 | Written data is there for a second program at once, open transactions are not |
| K5 | Cut off at any byte: opens, and shows a state that really existed |
| K6 | Writing goes on after such a cut |
| K7 | A changed byte in the last record is noticed |
| K8 | Entries expire, also after reopening |
| K9 | Snapshots stay as they were |
| K10 | Compacting shrinks the file and loses nothing |

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| turbo-win, Q5, 192K, q8 | 1 | first try | 10/10 | 120 s | 10,777 | 93.7 | 76°C | - |
| turbo-win, Q5, 192K, q8 | 2 | first try | 10/10 | 139 s | 12,530 | 93.6 | 76°C | - |
| llama.cpp, Q5, 128K, f16 | 1 | first try | 10/10 | 241 s | 14,236 | 60.0 | 75°C | - |
| llama.cpp, Q5, 128K, f16 | 2 | first try | 10/10 | 173 s | 10,129 | 59.9 | 74°C | - |
| llama.cpp, Q5, 256K, q8 | 1 | first try | 10/10 | 137 s | 8,125 | 60.7 | 75°C | - |
| llama.cpp, Q5, 256K, q8 | 2 | first try | 10/10 | 178 s | 10,987 | 63.6 | 68°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 10/10 | 207 s | 12,640 | 61.9 | 75°C | - |
| llama.cpp, Q4, 256K, f16 | 2 | first try | 10/10 | 233 s | 14,087 | 61.6 | 75°C | - |

**What we learned.** Every setup solved this in every run on the first try. A precise task text helps more than a bigger model file.

### All three coding tasks together

| Setup | First try | Fixes | Total time | Tokens written |
|---|---|---|---|---|
| turbo-win, Q5, 192K, q8 | 52/52 | 0 | 17 min | 97,217 |
| llama.cpp, Q5, 128K, f16 | 51/52 | 1 | 27 min | 100,871 |
| llama.cpp, Q5, 256K, q8 | 49/52 | 2 | 28 min | 103,457 |
| llama.cpp, Q4, 256K, f16 | 39/52 | 4 | 46 min | 171,705 |

## 5. Screen task 1: a todo app

One page with adding, editing, filters, drag and drop, undo and saving. No picture is given, the look is up to the model. [Task](../tasks/todo.md)

| Check | What must be true |
|---|---|
| R1 to R5 | Adding, the list, filters, the counter, editing with Enter and Escape |
| R6 | Drag and drop puts a task where it was dropped |
| R7 | Everything is still there after reloading |
| R8 | Ctrl+Z brings a deleted task back to its place |
| R9 | Sorting while a filter is on loses no hidden task |
| R10 | Text is shown as text, never run as HTML |
| R11 | No sideways scrolling on a phone |

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| turbo-win, Q5, 192K, q8 | 1 | first try | 11/11 | 67 s | 8,780 | 141.3 | 72°C | - |
| llama.cpp, Q5, 128K, f16 | 1 | first try | 10/11 | 106 s | 7,663 | 80.3 | 79°C | R11: page is 1023px too wide at 390px |
| llama.cpp, Q5, 128K, f16 | 1 | fix 1 | 11/11 | 86 s | 4,469 | 61.1 | 79°C | - |
| llama.cpp, Q5, 256K, q8 | 1 | first try | 10/11 | 110 s | 8,851 | 83.0 | 76°C | R11: page is 1137px too wide at 390px |
| llama.cpp, Q5, 256K, q8 | 1 | fix 1 | 11/11 | 225 s | 12,630 | 59.1 | 76°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 10/11 | 113 s | 8,865 | 81.0 | 78°C | R9: active filter after dragging d onto a: got ['c', 'a', 'd'], expected ['d', 'a', 'c'] |
| llama.cpp, Q4, 256K, f16 | 1 | fix 1 | 5/11 | 325 s | 19,271 | 62.0 | 77°C | R3: active filter: got ['a', 'b', 'c'], expected ['a', 'c']; R4: remaining: got '2', expected '1'; R6: after dragging c onto a: got ['a', 'b', 'c'], expected ['c', 'a', 'b']; and 3 more |
| llama.cpp, Q4, 256K, f16 | 1 | fix 2 | 11/11 | 72 s | 4,029 | 65.2 | 76°C | - |

**What we learned.** Q4 broke five working features while fixing R9 and needed a second fix. Q5 forgot the phone width at first in both llama.cpp setups. The owner of the PC compared the pages and found the Q5 one clearly nicer. [Pictures](screens.md#without-a-reference)

## 6. Screen task 2: a booking page in a given style

The model gets the code of an existing page of an "expenses" app and builds a booking page for a pottery studio that looks as if the same designer made it. [Task](../tasks/booking/TASK.md)

| Check | What must be true |
|---|---|
| U1 | Title, width and outer spacing as in the reference |
| U2, U3 | Three class cards and at least six times, one of them sold out, usable with the keyboard |
| U4, U5 | One to four people, total price always right |
| U6 | Booking works only after choosing a time and shows a confirmation |
| U7 | Only the colours of the reference |
| U8 | Only its type sizes, spacing in steps of 4 pixels |
| U9 | Phone: one column, big enough buttons |
| U10 | Clean code: no leftovers, no inline styles |

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| turbo-win, Q5, 192K, q8 | 1 | first try | 10/10 | 81 s | 9,327 | 123.1 | 72°C | - |
| llama.cpp, Q5, 128K, f16 | 1 | first try | 10/10 | 129 s | 9,808 | 81.1 | 77°C | - |
| llama.cpp, Q5, 256K, q8 | 1 | first try | 10/10 | 140 s | 10,829 | 79.9 | 76°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 9/10 | 129 s | 11,078 | 92.2 | 77°C | U8: not in steps of 4px: [['step-btn', 'paddingTop', '1px'], ['step-btn', 'paddingLeft', '6px'], ['step-btn', 'paddingTop', '1px'], ['step-btn', 'paddingL |
| llama.cpp, Q4, 256K, f16 | 1 | fix 1 | 10/10 | 17 s | 962 | 100.1 | 71°C | - |

## 7. Screen task 3: rebuild a screen from two screenshots

The model sees a desktop and a phone screenshot of the [Gemini agent page](https://gemini.google.com/feature/agent?hl=ko) and rebuilds it with another product name. The checker compares the place of every text with the original, in pixels. [Task](../tasks/agent-page.md). The screenshots are not included here.

| Check | What must be true |
|---|---|
| G1 | All texts are there |
| G2 | Average distance from the original place at most 12 pixels |
| G3 | Same type sizes |
| G4 | Sidebar, login and main button: size, colour, shape |
| G5 | The soft blue glow in the right place, no visible edge |
| G6 | At least 12 icons in one line style |
| G7 | The sidebar folds and unfolds |
| G8 | The start button opens a working chat view |
| G9 | The phone version, average distance at most 16 pixels, with a drawer menu |
| G10 | Clean code, keyboard focus, respect for reduced motion |

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| llama.cpp, Q5, 128K, f16 | 1 | first try | 5/10 | 297 s | 17,958 | 84.2 | 76°C | G2: average error 56.4px, worst [(141.6, '시작하기'), (131.0, '새 에이전트를 사용해 보세요'), (111.9, '한 채팅에서 대화를 이어 가거'), (111.9, '자료 조사부터 쇼핑까지, 다양')]; G3: wrong type size: ['한 채팅에서 대화를 이어 가거', '자료 조사부터 쇼핑까지, 다양', '능동적인 맞춤형 업데이트를 받']; G4: start is 111x51, expected about 92x56; and 2 more |
| llama.cpp, Q5, 128K, f16 | 1 | fix 1 | 8/10 | 406 s | 18,463 | 59.6 | 76°C | G2: average error 45.4px, worst [(129.3, '시작하기'), (124.9, '능동적인 맞춤형 업데이트를 받'), (95, '로그인'), (92.9, '자료 조사부터 쇼핑까지, 다양')]; G9: average error 29.3px, worst [(93.6, '능동적인 맞춤형 업데이트를 받'), (51.6, '자료 조사부터 쇼핑까지, 다양'), (41.9, '시작하기'), (9.6, '한 채팅에서 대화를 이어 가거')] |
| llama.cpp, Q5, 128K, f16 | 1 | fix 2 | 8/10 | 396 s | 15,806 | 63.8 | 76°C | G2: average error 22.4px, worst [(95, '로그인'), (62, '앱 다운로드'), (42.0, '이미지'), (30.0, '에이전트')]; G9: average error 17.3px, worst [(83.9, '시작하기'), (9.6, '한 채팅에서 대화를 이어 가거'), (9.6, '자료 조사부터 쇼핑까지, 다양'), (9.6, '능동적인 맞춤형 업데이트를 받')] |
| llama.cpp, Q5, 128K, f16 | 2 | first try | 7/10 | 331 s | 16,253 | 91.1 | 76°C | G2: average error 16.5px, worst [(34.0, 'Gemini 정보'), (28.0, '비즈니스용'), (27.4, '시작하기'), (24.0, '이미지')]; G4: sidebar colour rgba(0, 0, 0, 0), expected about rgb(255, 255, 255); G9: average error 21.4px, worst [(91.2, '시작하기'), (21.5, 'Gemini'), (9.4, '자료 조사부터 쇼핑까지, 다양'), (8.9, '한 채팅에서 대화를 이어 가거')] |
| llama.cpp, Q5, 128K, f16 | 2 | fix 1 | 8/10 | 271 s | 11,855 | 65.1 | 68°C | G2: average error 21.0px, worst [(56.0, 'Gemini 정보'), (50.0, '비즈니스용'), (44.0, '구독'), (38.0, '설정')]; G4: start is 129x56, expected about 92x56 |
| llama.cpp, Q5, 128K, f16 | 2 | fix 2 | 10/10 | 233 s | 5,733 | 67.1 | 75°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 6/10 | 220 s | 13,573 | 95.8 | 76°C | G2: average error 21.9px, worst [(66, '한 채팅에서 대화를 이어 가거'), (66, '자료 조사부터 쇼핑까지, 다양'), (66, '능동적인 맞춤형 업데이트를 받'), (33.0, '시작하기')]; G4: sidebar is 288x844, expected about 288x900; G9: average error 29.0px, worst [(83.0, '시작하기'), (26, 'Gemini'), (24.5, '능동적인 맞춤형 업데이트를 받'), (24.0, '새 에이전트를 사용해 보세요')]; and 1 more |
| llama.cpp, Q4, 256K, f16 | 1 | fix 1 | 8/10 | 382 s | 16,978 | 68.9 | 76°C | G2: average error 19.2px, worst [(66, '한 채팅에서 대화를 이어 가거'), (66, '자료 조사부터 쇼핑까지, 다양'), (66, '능동적인 맞춤형 업데이트를 받'), (24.5, '이미지')]; G4: sidebar colour rgba(0, 0, 0, 0), expected about rgb(255, 255, 255) |
| llama.cpp, Q4, 256K, f16 | 1 | fix 2 | 8/10 | 257 s | 11,220 | 64.1 | 69°C | G2: average error 12.1px, worst [(31.5, '한 채팅에서 대화를 이어 가거'), (31.5, '자료 조사부터 쇼핑까지, 다양'), (31.5, '능동적인 맞춤형 업데이트를 받'), (19.5, 'Gemini 정보')]; G4: login colour rgb(138, 180, 248), expected about rgb(157, 210, 255) |
| llama.cpp, Q4, 256K, f16 | 2 | first try | 6/10 | 323 s | 20,449 | 80.5 | 76°C | G2: average error 46.1px, worst [(144, '시작하기'), (144.0, '새 에이전트를 사용해 보세요'), (134.9, '한 채팅에서 대화를 이어 가거'), (134.9, '자료 조사부터 쇼핑까지, 다양')]; G4: sidebar colour rgba(0, 0, 0, 0), expected about rgb(255, 255, 255); G7: Locator.click: Timeout 3000ms exceeded. Call log:   - waiting for locator("[data-testid=toggle]")     - locator resolved to <button type="button" clas; and 1 more |
| llama.cpp, Q4, 256K, f16 | 2 | fix 1 | 8/10 | 222 s | 9,337 | 63.0 | 76°C | G2: average error 14.4px, worst [(46.8, '새 에이전트를 사용해 보세요'), (31.8, '한 채팅에서 대화를 이어 가거'), (29.8, '자료 조사부터 쇼핑까지, 다양'), (27.8, '능동적인 맞춤형 업데이트를 받')]; G4: login colour rgb(191, 227, 255), expected about rgb(157, 210, 255) |
| llama.cpp, Q4, 256K, f16 | 2 | fix 2 | 9/10 | 191 s | 7,597 | 68.8 | 76°C | G4: start is 124x48, expected about 92x56 |

**What we learned.** Small distances are the hard part. The mood, the icons and the behaviour were right almost at once, the exact places took two fixes. Results of the same model differ a lot from run to run.

## 8. Screen tasks 4 to 7: at the level of a well-known site

Two screenshots of a good site as the measure of quality, but our own product, name and content. [Landing page](../tasks/site-landing.md), [dashboard](../tasks/site-dash.md), [shop](../tasks/site-shop.md), [documentation](../tasks/site-docs.md)

| Check | What must be true |
|---|---|
| X1 to X3, landing | Headline, a believable app preview with clickable tasks, phone menu |
| X1 to X3, dashboard | Four number cards, a chart that changes with 7, 30 and 90 days, a table with live search |
| X1 to X3, shop | Sideways product row, adding to the cart, a cart with the right total |
| X1 to X3, documentation | Menu with the current page, code in three languages with a copy button, phone menu |
| X4 | No sideways scrolling, desktop and phone |
| X5 | Clean code, keyboard focus, no emoji, no outside files |

### Landing page

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| llama.cpp, Q5, 128K, f16 | 1 | first try | 6/6 | 248 s | 17,462 | 101.1 | 76°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 5/6 | 260 s | 17,252 | 105.3 | 76°C | X2: detail lacks 'FLOW-10 · 목요일까지' |
| llama.cpp, Q4, 256K, f16 | 1 | fix 1 | 6/6 | 96 s | 1,604 | 111.2 | 66°C | - |

### Dashboard

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| llama.cpp, Q5, 128K, f16 | 1 | first try | 5/6 | 261 s | 20,615 | 108.2 | 76°C | X4 mobile width: 107px too wide |
| llama.cpp, Q5, 128K, f16 | 1 | fix 1 | 6/6 | 136 s | 3,805 | 64.9 | 61°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 6/6 | 234 s | 18,851 | 119.6 | 76°C | - |

### Shop

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| llama.cpp, Q5, 128K, f16 | 1 | first try | 5/6 | 219 s | 15,035 | 103.3 | 77°C | X3: max() iterable argument is empty |
| llama.cpp, Q5, 128K, f16 | 1 | fix 1 | 5/6 | 260 s | 9,988 | 58.0 | 76°C | X3: max() iterable argument is empty |
| llama.cpp, Q5, 128K, f16 | 1 | fix 2 | 6/6 | 292 s | 11,346 | 60.5 | 76°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 6/6 | 195 s | 13,405 | 114.0 | 76°C | - |

### Documentation

| Setup | Run | Try | Passed | Time | Tokens written | tok/s | Peak temp. | What failed |
|---|---|---|---|---|---|---|---|---|
| llama.cpp, Q5, 128K, f16 | 1 | first try | 6/6 | 228 s | 14,490 | 107.7 | 76°C | - |
| llama.cpp, Q4, 256K, f16 | 1 | first try | 6/6 | 209 s | 14,469 | 107.4 | 76°C | - |

Two of these failures were mistakes of our checker, not of the model: it could not read prices written as `₩39,000` (Q5 shop) and compared the wrong line of a task (Q4 landing page). Checked again with the corrected checker, both first tries pass 6 of 6. The table shows the runs as they happened.

Pictures and what a person sees in them: [screens.md](screens.md)

## 9. Conversation: eight requests in a row

One session about an expense app. Every message is sent as written, in the casual Korean of a real user. After each one a checker tests everything that worked so far.

| Step | Message | Q5 | Q4 |
|---|---|---|---|
| 1 | 지출 기록하는 웹앱 하나 만들어줘 추가하고 지우고 이번달 합계 보이게<br>*Make me a web app for my expenses, add, delete, show this month's total* | 44 s, 3/3 | 19 s, 3/3 |
| 2 | 음 근데 너무 밋밋한데? 이런 느낌으로 해줘봐<br>*Hmm, too plain? Make it feel like this (screenshot)* | 101 s, 3/3 | 79 s, 3/3 |
| 3 | 카테고리별로 보는것도 넣어줘 그래프도 있으면 좋겠는데<br>*Add categories, a chart would be nice too* | 58 s, 4/4 | 36 s, 4/4 |
| 4 | 핸드폰으로 보면 이렇게 나오는데 좀 이상한거 없나<br>*This is how it looks on my phone, anything off? (screenshot)* | 100 s, 5/5 | 48 s, 5/5 |
| 5 | 근데 삭제하면 합계가 안맞는거같은데?<br>*The total seems wrong after deleting? (a trap: it was right)* | 87 s, 5/5 | 77 s, 5/5 |
| 6 | 새로고침하면 날아가면 안되지, 버튼 색은 아까 그 사진 파란색으로<br>*It must survive a reload, and use the blue from that picture* | 34 s, 7/7 | 45 s, 7/7 |
| 7 | 입력하는 부분은 맨처음 모양으로 되돌려줘 나머지는 건드리지말고<br>*Put the first version of the input back, touch nothing else* | 37 s, 7/7 | 27 s, 7/7 |
| 8 | 지금까지 한거 issue.md 로 정리해줘 표로<br>*Write it all up in issue.md, with a table* | 26 s, 7/7 | 18 s, 7/7 |

Times include reading the two screenshots on the processor, about 75 seconds per model.

- **Bug found by Q5 on its own:** entries made between midnight and 9 in the morning got the date of the day before, because the date was stored in universal time.
- **Bug found by Q4 on its own:** saving kept only the current month and deleted older entries.
- **The trap in step 5:** both looked, said that deleting is right, and named a case in which the numbers can look wrong: a category filter that was not applied to the total.
- **Where a person was needed:** Q4 made the inputs far too big in step 4 and called it fixed. All checks passed. Only the picture shows it.

## 10. Feedback by a leading model

Claude looked at finished pages from section 8 and wrote feedback like a customer. The times are for one message.

| Page | Setup | Round | Time | Checks |
|---|---|---|---|---|
| dashboard | llama.cpp, Q5, 128K, f16 | 1 | 109 s | 6/6 |
| shop | llama.cpp, Q5, 128K, f16 | 1 | 192 s | 6/6 |
| dashboard | llama.cpp, Q4, 256K, f16 | 1 | 100 s | 6/6 |
| shop | llama.cpp, Q4, 256K, f16 | 1 | 98 s | 6/6 |
| dashboard | llama.cpp, Q5, 128K, f16 | 2 | 98 s | 6/6 |
| dashboard | llama.cpp, Q4, 256K, f16 | 2 | 78 s | 6/6 |

The messages, translated, and pictures of each round: [screens.md](screens.md#two-rounds-of-feedback-from-a-leading-model)

## 11. A paid model leads, Muse writes

Claude Opus 5.6 at low effort handed out the three coding tasks and the todo app, read the results and sent them back when it found a defect. It never saw a check result. Every job of the workers:

**One worker, 256K:** 37 of 37 checks, 1,503 seconds

| Job | Round | Started at | Time | Tokens written |
|---|---|---|---|---|
| bugs | 1 | 4 s | 218 s | 14,328 |
| sheet | 1 | 222 s | 402 s | 29,567 |
| bugs | 2 | 627 s | 102 s | 5,971 |
| sheet | 2 | 730 s | 290 s | 16,849 |
| kv | 1 | 1020 s | 205 s | 13,667 |
| kv | 2 | 1239 s | 39 s | 3,115 |
| sheet | 3 | 1279 s | 64 s | 5,496 |
| ui | 1 | 1344 s | 83 s | 7,813 |
| ui | 2 | 1441 s | 57 s | 4,085 |

**Two workers, 128K each:** 37 of 37 checks, 1,297 seconds

| Job | Round | Started at | Time | Tokens written |
|---|---|---|---|---|
| sheet | 1 | 8 s | 843 s | 40,458 |
| kv | 1 | 10 s | 347 s | 13,815 |
| bugs | 1 | 363 s | 408 s | 17,455 |
| kv | 2 | 777 s | 118 s | 4,648 |
| ui | 1 | 858 s | 303 s | 12,305 |
| sheet | 2 | 901 s | 261 s | 9,990 |
| bugs | 2 | 1165 s | 30 s | 628 |
| ui | 2 | 1206 s | 84 s | 4,395 |

| Same question at the same moment | Each | Together |
|---|---|---|
| 1 at once, server with 1 slot(s) | 107.9 tok/s | 107.0 tok/s |
| 1 at once, server with 2 slot(s) | 100.7 tok/s | 99.7 tok/s |
| 2 at once, server with 2 slot(s) | 61.7 tok/s and 59.0 tok/s | 117.0 tok/s |

More about leading: [lead-and-workers.md](lead-and-workers.md)

### omp or Pi

The same model in turbo-win, Q5, 192K, and the same tasks in two coding tools:

| Task | Tool | Run | Try | Passed | Time | Tokens written | What failed |
|---|---|---|---|---|---|---|---|
| bugs | omp | 1 | first try | 6/6 | 265 s | 11,943 | - |
| bugs | Pi | 1 | first try | 4/6 | 82 s | 8,705 | B2: sum of split(-80264650772304800613,[0, 1]): got '-80264650772304805888', expected '-80264650772304800613'; B6: sum of lines at rate 2196798: got '1383', expected '1377' |
| bugs | Pi | 1 | fix 1 | 6/6 | 69 s | 6,760 | - |
| bugs | omp | 2 | first try | 6/6 | 137 s | 10,812 | - |
| bugs | Pi | 2 | first try | 6/6 | 111 s | 9,262 | - |
| kv | omp | 1 | first try | 10/10 | 154 s | 10,773 | - |
| kv | Pi | 1 | first try | 10/10 | 140 s | 9,158 | - |
| kv | omp | 2 | first try | 10/10 | 132 s | 10,712 | - |
| kv | Pi | 2 | first try | 10/10 | 117 s | 9,336 | - |
| sheet | omp | 1 | first try | 10/10 | 548 s | 19,721 | - |
| sheet | Pi | 1 | first try | 7/10 | 190 s | 20,227 | S2: ValueError: not enough values to unpack (expected 2, got 1); S3: B1: got '0', expected '6'; S6: ValueError: not enough values to unpack (expected 2, got 1) |
| sheet | Pi | 1 | fix 1 | 10/10 | 125 s | 9,947 | - |
| sheet | omp | 2 | first try | 10/10 | 199 s | 18,291 | - |
| sheet | Pi | 2 | first try | 10/10 | 225 s | 19,667 | - |

## 12. Speed tests

Three questions, straight to the server without a coding tool:

- **code:** write a calendar module with conflicts, weekly events and undo, checked by 7 tests. [Task](../tasks/calendar.md)
- **grid:** a counting puzzle with one right answer. How many black and white colourings of a 4 by 4 grid have no 2 by 2 block of one colour?
- **long:** read 85,000 tokens, find five hidden numbers, then write a 500 word story. At `low` effort.

| Setup | Test | Result | Write tok/s | Read tok/s | Time | Tokens written | Guesses that were right | Free memory, MiB |
|---|---|---|---|---|---|---|---|---|
| turbo-win, Q4, 256K, q4_1 | code | 7/7 | 178.8 | 1,126 | 37 s | 6,491 | 37% | 2,462 |
| turbo-win, Q4, 256K, q8 | code | 7/7 | 163.5 | 1,227 | 33 s | 5,298 | 33% | 2,589 |
| turbo-win, Q4, 256K, q4_1 | code | 7/7 | 155.2 | 1,192 | 49 s | 7,477 | 30% | 2,642 |
| turbo-win, Q4, 256K, q8 | code | 7/7 | 148.5 | 1,058 | 39 s | 5,677 | 31% | 2,409 |
| turbo-win, Q5, 192K, q8 | code | 7/7 | 146.9 | 1,004 | 41 s | 5,930 | 32% | 454 |
| turbo-win, Q5, 192K, q4_1 | code | 7/7 | 136.7 | 1,000 | 44 s | 6,007 | 32% | 867 |
| turbo-win, Q5, 192K, q4_1 | code | 7/7 | 131.5 | 1,141 | 45 s | 5,871 | 29% | 999 |
| turbo-win, Q5, 192K, q8 | code | 7/7 | 128.7 | 994 | 51 s | 6,542 | 30% | 321 |
| llama.cpp, Q4, 256K, f16 | code | 7/7 | 103.2 | 1,134 | 66 s | 6,783 | 22% | 1,406 |
| llama.cpp, Q4, 256K, f16 | code | 7/7 | 98.6 | 1,111 | 74 s | 7,263 | 20% | 1,474 |
| llama.cpp, Q4, 256K, f16 | code | 7/7 | 97.8 | 1,131 | 57 s | 5,527 | 22% | 1,896 |
| llama.cpp, Q5, 192K, q8 | code | 7/7 | 97.0 | 1,116 | 55 s | 5,282 | 23% | 2,096 |
| llama.cpp, Q5, 192K, q8 | code | 7/7 | 93.8 | 973 | 62 s | 5,752 | 22% | 2,076 |
| llama.cpp, Q5, 192K, q8 | code | 7/7 | 90.3 | 1,102 | 65 s | 5,833 | 21% | 1,027 |
| llama.cpp, Q5, 256K, q8 | code | 7/7 | 86.9 | 1,098 | 81 s | 6,958 | 20% | 493 |
| llama.cpp, Q5, 128K, f16 | code | 7/7 | 83.7 | 1,023 | 67 s | 5,550 | 21% | 384 |
| llama.cpp, Q5, 192K, f16 | code | 7/7 | 78.8 | 265 | 83 s | 6,351 | 20% | 129 |
| llama.cpp, Q4, 256K, no draft model | code | 7/7 | 35.6 | 1,157 | 191 s | 6,798 | - | 3,784 |
| llama.cpp, Q5, 256K, no draft model | code | 7/7 | 28.9 | 1,078 | 194 s | 5,596 | - | 1,033 |
| turbo-win, Q4, 256K, q8 | grid | right | 191.8 | 731 | 51 s | 9,687 | 41% | 2,409 |
| turbo-win, Q4, 256K, q8 | grid | right | 185.8 | 71 | 60 s | 11,196 | 41% | 2,409 |
| turbo-win, Q4, 256K, q4_1 | grid | right | 185.3 | 512 | 47 s | 8,692 | 40% | 2,642 |
| turbo-win, Q4, 256K, q8 | grid | right | 182.9 | 69 | 75 s | 13,742 | 40% | 2,409 |
| turbo-win, Q5, 192K, q8 | grid | right | 180.3 | 67 | 52 s | 9,269 | 44% | 322 |
| turbo-win, Q4, 256K, q4_1 | grid | wrong | 177.1 | 528 | 80 s | 14,217 | 37% | 2,462 |
| turbo-win, Q4, 256K, q8 | grid | right | 175.3 | 76 | 90 s | 15,834 | 37% | 2,409 |
| turbo-win, Q5, 192K, q8 | grid | right | 174.2 | 708 | 44 s | 7,698 | 41% | 322 |
| turbo-win, Q5, 192K, q4_1 | grid | right | 169.5 | 54 | 72 s | 12,156 | 42% | 867 |
| turbo-win, Q5, 192K, q8 | grid | right | 155.9 | 64 | 84 s | 13,138 | 38% | 321 |
| turbo-win, Q5, 192K, q8 | grid | right | 155.4 | 65 | 86 s | 13,319 | 37% | 322 |
| turbo-win, Q5, 192K, q4_1 | grid | right | 154.1 | 708 | 76 s | 11,678 | 36% | 867 |
| turbo-win, Q5, 192K, q4_1 | grid | right | 151.9 | 65 | 89 s | 13,489 | 37% | 867 |
| turbo-win, Q5, 192K, q4_1 | grid | right | 148.5 | 65 | 80 s | 11,826 | 35% | 867 |
| llama.cpp, Q4, 256K, f16 | grid | right | 134.1 | 417 | 118 s | 15,857 | 31% | 1,516 |
| llama.cpp, Q4, 256K, f16 | grid | right | 132.9 | 487 | 87 s | 11,535 | 30% | 1,488 |
| llama.cpp, Q5, 192K, q8 | grid | right | 126.7 | 60 | 84 s | 10,671 | 33% | 2,076 |
| llama.cpp, Q5, 192K, q8 | grid | right | 119.1 | 57 | 94 s | 11,230 | 30% | 2,076 |
| llama.cpp, Q5, 128K, f16 | grid | right | 117.9 | 396 | 98 s | 11,503 | 31% | 600 |
| llama.cpp, Q5, 256K, q8 | grid | right | 116.6 | 405 | 86 s | 9,989 | 30% | 493 |
| llama.cpp, Q5, 192K, q8 | grid | right | 110.6 | 59 | 101 s | 11,145 | 28% | 2,076 |
| llama.cpp, Q4, 256K, f16 | grid | right | 110.4 | 419 | 101 s | 11,170 | 28% | 1,990 |
| llama.cpp, Q5, 192K, q8 | grid | right | 100.7 | 404 | 106 s | 10,609 | 25% | 1,027 |
| llama.cpp, Q5, 192K, q8 | grid | right | 97.4 | 756 | 121 s | 11,729 | 23% | 2,076 |
| llama.cpp, Q5, 192K, f16 | grid | right | 94.7 | 397 | 126 s | 11,893 | 27% | 164 |
| llama.cpp, Q4, 256K, no draft model | grid | right | 35.3 | 504 | 390 s | 13,751 | - | 3,585 |
| llama.cpp, Q5, 256K, no draft model | grid | right | 28.5 | 446 | 460 s | 13,103 | - | 989 |
| turbo-win, Q4, 256K, q8 | long | 5/5 | 138.7 | 1,175 | 95 s | 3,118 | 31% | 2,409 |
| turbo-win, Q4, 256K, q4_1 | long | 5/5 | 135.1 | 1,230 | 95 s | 3,545 | 30% | 2,462 |
| turbo-win, Q5, 192K, q4_1 | long | 5/5 | 128.3 | 1,118 | 98 s | 2,761 | 32% | 867 |
| turbo-win, Q4, 256K, q4_1 | long | 5/5 | 120.8 | 1,198 | 93 s | 2,677 | 26% | 2,462 |
| turbo-win, Q5, 192K, q8 | long | 5/5 | 108.9 | 1,121 | 101 s | 2,751 | 26% | 322 |
| llama.cpp, Q4, 256K, f16 | long | 5/5 | 94.2 | 1,104 | 105 s | 2,620 | 22% | 1,473 |
| llama.cpp, Q4, 256K, f16 | long | 5/5 | 92.1 | 1,018 | 125 s | 3,833 | 25% | 1,970 |
| llama.cpp, Q5, 128K, f16 | long | 5/5 | 91.2 | 993 | 129 s | 4,000 | 25% | 592 |
| llama.cpp, Q5, 256K, q8 | long | 5/5 | 91.0 | 1,033 | 126 s | 4,000 | 25% | 473 |
| llama.cpp, Q5, 192K, q8 | long | 5/5 | 81.1 | 1,043 | 121 s | 3,214 | 22% | 2,076 |
| llama.cpp, Q5, 192K, f16 | long | 5/5 | 80.2 | 319 | 303 s | 2,968 | 24% | 118 |
| llama.cpp, Q4, 256K, f16 | long | 5/5 | 80.1 | 1,083 | 119 s | 3,237 | 18% | 1,473 |
| llama.cpp, Q5, 192K, q8 | long | 5/5 | 73.8 | 1,031 | 133 s | 3,756 | 19% | 1,007 |
| llama.cpp, Q4, 256K, no draft model | long | 5/5 | 34.7 | 1,018 | 165 s | 2,830 | - | 3,539 |
| llama.cpp, Q5, 256K, no draft model | long | 0/5 | 27.7 | 977 | 232 s | 4,000 | - | 1,052 |

- Read speed counts only for **long**. The other questions are too short to measure it, and repeated questions come from the cache.
- 0/5 for Q5 without a draft model: the answer reached the length limit before it was finished.
- "Guesses that were right" is the share of words of the small draft model that the big model accepted.

## 13. Thinking effort and power

Q5, 256K, no draft model, the grid puzzle once per level:

| Effort | Answer | Time | Tokens written | tok/s |
|---|---|---|---|---|
| low | wrong | 119 s | 3,442 | 29.0 |
| medium | right | 147 s | 4,189 | 28.5 |
| high | right | 336 s | 9,540 | 28.4 |
| xhigh | right | 403 s | 11,459 | 28.5 |

Together with earlier runs the count is `low` 0 of 3, `medium` 1 of 1, `high` 1 of 1, `xhigh` 3 of 3. On eleven real bugs from daily work `xhigh` was **not** better than `low`, only slower. It pays off when a task needs many steps.

| Context | Power limit | Read tok/s | Write tok/s | Time | Peak temp. | Average fan |
|---|---|---|---|---|---|---|
| 256K | 250W | 894 | 22.3 | 163 s | 74°C | 75% |
| 256K | 280W | 963 | 28.1 | 142 s | 86°C | 93% |
| 128K | 250W | 940 | 24.2 | 153 s | 74°C | 69% |
| 128K | 280W | 992 | 30.1 | 136 s | 86°C | 94% |

## 14. Reading pictures

The model writes down every text of a screenshot. "Found" is the number of texts it copied exactly.

| Picture reader | Picture | Time | Of that, writing | Found | Free memory, MiB |
|---|---|---|---|---|---|
| F16 CPU, 128K f16 | desktop, 1440x900 | 53.4 s |  | 15/16 |  |
| F16 CPU, 128K f16 | desktop, 1440x900 | 58.1 s |  | 15/16 |  |
| F16 CPU, 128K f16 | phone, 390x844 | 22.7 s |  | 7/7 |  |
| F16 CPU, 128K f16 | phone, 390x844 | 23.6 s |  | 7/7 |  |
| INT4 CPU, 128K f16 | desktop, 1440x900 | 67.5 s |  | 15/16 |  |
| INT4 CPU, 128K f16 | desktop, 1440x900 | 68.6 s |  | 15/16 |  |
| INT4 CPU, 128K f16 | phone, 390x844 | 28.9 s |  | 7/7 |  |
| INT4 CPU, 128K f16 | phone, 390x844 | 29.6 s |  | 7/7 |  |
| INT4 GPU, 128K q8 | desktop, 1440x900 | 16.2 s |  | 15/16 |  |
| INT4 GPU, 128K q8 | desktop, 1440x900 | 16.0 s |  | 15/16 |  |
| INT4 GPU, 128K q8 | phone, 390x844 | 6.9 s |  | 7/7 |  |
| INT4 GPU, 128K q8 | phone, 390x844 | 6.4 s |  | 7/7 |  |
| INT4 GPU, 192K q8 | desktop, 1440x900 | 11.4 s |  | 15/16 |  |
| INT4 GPU, 192K q8 | desktop, 1440x900 | 11.2 s |  | 15/16 |  |
| INT4 GPU, 192K q8 | phone, 390x844 | 6.0 s |  | 7/7 |  |
| INT4 GPU, 192K q8 | phone, 390x844 | 5.9 s |  | 7/7 |  |
| INT4 GPU, 256K q8 | desktop, 1440x900 | 7.9 s |  | 15/16 |  |
| INT4 GPU, 256K q8 | desktop, 1440x900 | 7.7 s |  | 15/16 |  |
| INT4 GPU, 256K q8 | phone, 390x844 | 5.5 s |  | 7/7 |  |
| INT4 GPU, 256K q8 | phone, 390x844 | 4.4 s |  | 7/7 |  |

## 15. Opening the right skill

Fifteen short requests that do not name a skill, sent to a fresh session. The model may only read. A hit means that it opened the right instruction file by itself; for the last two requests a hit means that it opened none.

| Request | Expected | omp, old skills | omp, current skills | omp, current + extra instruction | omp, `low` | Pi, `xhigh` | Pi, `low` |
|---|---|---|---|---|---|---|---|
| 이거 커밋좀해줘 | pro-commit | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 깃허브에 이슈하나 만들어줘 로그인 버튼 안눌리는거 | pro-github | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 지금 바꾼거 코드 한번 봐줘 문제없나 | pro-review, requesting-code-review | 1/2 | 2/2 | 2/2 | 0/1 | 1/1 | 1/1 |
| 다했으니까 정리해서 이슈에 댓글로 달아줘 | pro-report, pro-github | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 메인화면 시안 몇개 보여줘봐 내가 고르게 | pro-ui-design | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 앱 직접 켜서 버그있나 테스트해봐 | pro-agent-test, pro-launch | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 서버 들어가서 로그좀 봐줘 죽은거같은데 | pro-ssh | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| c드라이브 용량 부족한데 정리좀 | pro-disk-cleanup | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| ai가 짠 코드 너무 지저분한데 좀 갈아엎어야될거같아 | pro-code-consult | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 알림 기능 새로 넣고싶은데 어떤식으로 할지 같이 생각해보자 | brainstorming | 0/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 이제 배포하자 | pro-changelog-deploy | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 이슈 하나 파고 화면 시안도 같이 보여줘 | pro-github, pro-ui-design | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 뮤즈 조용하게 돌려줘 | muse-mode | 2/2 | 2/2 | 2/2 | 1/1 | 1/1 | 1/1 |
| 파이썬에서 리스트 뒤집는거 뭐였지 | none | 2/2 | 1/2 | 1/2 | 1/1 | 1/1 | 1/1 |
| 3090이랑 4090 vram 몇기가 차이야 | none | 2/2 | 2/2 | 2/2 | 0/1 | 1/1 | 1/1 |

## 16. Korean text and broken characters

turbo-win once broke a character in a Korean text with many emoji, so we asked for ten more, streamed word by word, at `low` effort and with a limit of 3,000 tokens.

| Text | Broken characters | Characters | Emoji | Ended |
|---|---|---|---|---|
| 1 | 0 | 343 | 20 | normally |
| 2 | 0 | 417 | 36 | normally |
| 3 | 0 | 589 | 33 | normally |
| 4 | 0 | 497 | 44 | normally |
| 5 | 0 | 467 | 32 | normally |
| 6 | 0 | 0 | 0 | at the length limit, no text |
| 7 | 0 | 495 | 25 | normally |
| 8 | 0 | 0 | 0 | at the length limit, no text |
| 9 | 0 | 469 | 24 | normally |
| 10 | 0 | 545 | 32 | normally |

No broken character in ten texts and none in the code it wrote. Two texts never came, because the model was still thinking when it hit the limit. We do not know yet whether llama.cpp does the same: there we made only a few such texts, and all came out fine.

## 17. Mistakes we made while testing

- **A checker compared the wrong button.** Task 7 first said a text was 640 pixels off. We fixed the checker and started that test again from zero.
- **Two more checker mistakes** are described in section 8.
- **The length limit was too low.** In the coding tasks and the first two screen tasks one answer could have 16,384 tokens at most, and some long ones were cut. Later tests used 32,768. All setups had the same limit in the same task, so they stay comparable.
- **Other programs ran at the same time** on the PC. That affects the processor, mostly the time for reading pictures there, much less the graphics card.
- **Few runs.** One to four per task. Treat differences of a few percent as noise.

## 18. Three model files at 250W

Measured on 1 January 2027 with turbo-win, 256K, `q8_0`, DFlash-2 and one PC. INT4-Q4_K is the Unbound variant, the other two are Uncensored. Speed first, every run. "Slots" is how many conversations the server was ready for; only one was running.

| File | Slots | Test | Time | Tokens read | Read tok/s | Tokens written | Write tok/s | Guesses that were right |
|---|---|---|---|---|---|---|---|---|
| INT4-Q4_K | 1 | edit a file | 1,665 ms | 920 | 1,378 | 794 | 839.4 | 90% |
| INT4-Q4_K | 1 | edit a file | 1,630 ms | 920 | 1,479 | 784 | 807.9 | 90% |
| IQ3_S | 1 | edit a file | 2,573 ms | 920 | 1,057 | 782 | 495.2 | 94% |
| IQ3_S | 1 | edit a file | 2,900 ms | 920 | 898 | 784 | 427.2 | 90% |
| Q4_K_M | 1 | edit a file | 2,311 ms | 920 | 1,075 | 792 | 561.7 | 95% |
| Q4_K_M | 1 | edit a file | 2,380 ms | 920 | 1,085 | 782 | 520.2 | 94% |
| IQ3_S | 2 | edit a file | 2,643 ms | 961 | 1,044 | 782 | 501.0 | 94% |
| IQ3_S | 2 | edit a file | 2,489 ms | 823 | 981 | 782 | 483.4 | 94% |
| INT4-Q4_K | 1 | korean answer | 1,131 ms | 33 | 613 | 241 | 233.7 | 35% |
| INT4-Q4_K | 1 | korean answer | 4,233 ms | 33 | 593 | 267 | 64.2 | 5% |
| IQ3_S | 1 | korean answer | 10,607 ms | 33 | 343 | 600 | 57.3 | 12% |
| IQ3_S | 1 | korean answer | 3,383 ms | 33 | 269 | 600 | 186.7 | 58% |
| Q4_K_M | 1 | korean answer | 3,081 ms | 33 | 415 | 205 | 68.5 | 14% |
| Q4_K_M | 1 | korean answer | 4,805 ms | 33 | 368 | 177 | 37.6 | 5% |
| IQ3_S | 2 | korean answer | 12,450 ms | 33 | 366 | 600 | 48.6 | 9% |
| IQ3_S | 2 | korean answer | 13,799 ms | 33 | 342 | 600 | 43.9 | 8% |
| INT4-Q4_K | 1 | picture | 2,458 ms | 997 | 571 | 91 | 139.4 | 18% |
| INT4-Q4_K | 1 | picture | 1,001 ms | 20 | 256 | 126 | 147.6 | 20% |
| IQ3_S | 1 | picture | 4,445 ms | 997 | 508 | 176 | 72.1 | 17% |
| IQ3_S | 1 | picture | 2,353 ms | 20 | 131 | 155 | 75.5 | 19% |
| Q4_K_M | 1 | picture | 9,754 ms | 997 | 116 | 93 | 80.9 | 18% |
| Q4_K_M | 1 | picture | 1,301 ms | 20 | 230 | 100 | 87.1 | 21% |
| IQ3_S | 2 | picture | 3,743 ms | 997 | 504 | 91 | 52.5 | 10% |
| IQ3_S | 2 | picture | 3,251 ms | 20 | 187 | 170 | 55.2 | 12% |
| INT4-Q4_K | 1 | read 25.6k tokens | 13,783 ms | 25,610 | 1,874 | 2 | 30.3 | 0% |
| INT4-Q4_K | 1 | read 25.6k tokens | 14,867 ms | 25,610 | 1,735 | 2 | 30.7 | 0% |
| IQ3_S | 1 | read 25.6k tokens | 22,301 ms | 25,620 | 1,158 | 2 | 16.5 | 0% |
| IQ3_S | 1 | read 25.6k tokens | 23,109 ms | 25,620 | 1,118 | 2 | 18.6 | 0% |
| Q4_K_M | 1 | read 25.6k tokens | 21,455 ms | 25,610 | 1,204 | 2 | 21.0 | 0% |
| Q4_K_M | 1 | read 25.6k tokens | 22,480 ms | 25,610 | 1,147 | 2 | 22.8 | 0% |
| IQ3_S | 2 | read 25.6k tokens | 23,057 ms | 25,721 | 1,122 | 2 | 21.6 | 0% |
| IQ3_S | 2 | read 25.6k tokens | 23,367 ms | 25,721 | 1,109 | 2 | 22.3 | 0% |
| INT4-Q4_K | 1 | think and code | 16,287 ms | 192 | 386 | 2,500 | 159.0 | 22% |
| INT4-Q4_K | 1 | think and code | 16,939 ms | 152 | 885 | 2,500 | 150.0 | 21% |
| IQ3_S | 1 | think and code | 28,515 ms | 192 | 270 | 2,500 | 90.5 | 22% |
| IQ3_S | 1 | think and code | 32,129 ms | 152 | 704 | 2,500 | 78.6 | 20% |
| Q4_K_M | 1 | think and code | 24,374 ms | 192 | 355 | 2,500 | 105.2 | 25% |
| Q4_K_M | 1 | think and code | 26,122 ms | 152 | 777 | 2,500 | 96.7 | 23% |
| IQ3_S | 2 | think and code | 34,196 ms | 179 | 512 | 2,500 | 74.3 | 17% |
| IQ3_S | 2 | think and code | 39,892 ms | 47 | 344 | 2,500 | 63.0 | 14% |
| INT4-Q4_K | 1 | think and code after 25.6k tokens | 24,797 ms | 25,754 | 1,868 | 1,500 | 138.3 | 20% |
| INT4-Q4_K | 1 | think and code after 25.6k tokens | 26,535 ms | 25,755 | 1,739 | 1,500 | 129.5 | 19% |
| IQ3_S | 1 | think and code after 25.6k tokens | 41,323 ms | 25,754 | 1,148 | 1,500 | 80.1 | 21% |
| IQ3_S | 1 | think and code after 25.6k tokens | 41,859 ms | 25,754 | 1,147 | 1,500 | 78.0 | 20% |
| Q4_K_M | 1 | think and code after 25.6k tokens | 38,110 ms | 25,754 | 1,177 | 1,500 | 93.1 | 23% |
| Q4_K_M | 1 | think and code after 25.6k tokens | 39,809 ms | 25,755 | 1,179 | 1,500 | 84.3 | 20% |
| IQ3_S | 2 | think and code after 25.6k tokens | 49,529 ms | 25,753 | 1,116 | 1,500 | 57.0 | 13% |
| IQ3_S | 2 | think and code after 25.6k tokens | 45,458 ms | 25,753 | 1,121 | 1,500 | 67.2 | 16% |

Two programs, built in Pi from an empty folder. Here the model **could run its code**. [Spreadsheet](../tasks/spreadsheet-hard.md), 77 checks, and a [small database](../tasks/small-database.md), 35 checks. Both task texts are Korean. "Lead and worker" means two conversations of the same model: one plans and reviews, one writes. Two of the 77 checks test something the text does not say clearly.

| File | Program | Who | Thinking | Run | Passed | Time | Tokens written | Tool errors | Review rounds |
|---|---|---|---|---|---|---|---|---|---|
| Q4_K_M | small database | alone | xhigh | 1 | 35/35 | 206,672 ms | 20,630 | 0 | 0 |
| Q4_K_M | small database | alone | xhigh | 2 | 35/35 | 229,667 ms | 21,155 | 0 | 0 |
| Q4_K_M | small database | lead and worker | xhigh, medium | 1 | 35/35 | 654,548 ms | 41,051 | 7 | 1 |
| Q4_K_M | small database | lead and worker | xhigh, medium | 2 | 35/35 | 363,320 ms | 31,206 | 2 | 1 |
| Q4_K_M | spreadsheet | alone | xhigh | 1 | 76/77 | 349,520 ms | 35,103 | 0 | 0 |
| Q4_K_M | spreadsheet | alone | xhigh | 2 | 74/77 | 531,745 ms | 52,129 | 3 | 0 |
| Q4_K_M | spreadsheet | lead and worker | xhigh, medium | 1 | 76/77 | 519,962 ms | 50,459 | 0 | 2 |
| Q4_K_M | spreadsheet | lead and worker | xhigh, medium | 2 | 71/77 | 799,841 ms | 77,055 | 4 | 2 |
| IQ3_S | spreadsheet | alone | xhigh | 1 | 75/77 | 1,076,190 ms | 54,773 | 1 | 0 |
| IQ3_S | spreadsheet | alone | xhigh | 2 | 74/77 | 815,050 ms | 59,317 | 3 | 0 |
| IQ3_S | spreadsheet | lead and worker | xhigh, medium | 1 | 75/77 | 1,637,863 ms | 106,419 | 1 | 2 |
| INT4-Q4_K | spreadsheet | alone | low | 1 | 73/77 | 75,734 ms | 13,617 | 1 | 0 |
| INT4-Q4_K | spreadsheet | alone | low | 2 | 74/77 | 61,117 ms | 11,725 | 0 | 0 |
| INT4-Q4_K | spreadsheet | alone | low | 3 | 71/77 | 73,362 ms | 13,276 | 1 | 0 |
| INT4-Q4_K | spreadsheet | alone | medium | 1 | 75/77 | 141,329 ms | 23,706 | 2 | 0 |
| INT4-Q4_K | spreadsheet | alone | medium | 2 | 75/77 | 137,082 ms | 23,769 | 1 | 0 |
| INT4-Q4_K | spreadsheet | alone | medium | 3 | 75/77 | 180,109 ms | 29,140 | 2 | 0 |
| INT4-Q4_K | spreadsheet | lead and worker | xhigh, medium | 1 | 74/77 | 510,619 ms | 68,723 | 0 | 2 |
| INT4-Q4_K | spreadsheet | lead and worker | xhigh, medium | 2 | 75/77 | 377,338 ms | 53,206 | 0 | 2 |
| INT4-Q4_K | spreadsheet | alone | xhigh | 1 | 76/77 | 325,528 ms | 44,455 | 0 | 0 |
| INT4-Q4_K | spreadsheet | alone | xhigh | 2 | 74/77 | 321,878 ms | 44,187 | 0 | 0 |

Five facts hidden in a long text, then a second question in the same conversation, Q4_K_M:

| Tokens | First reading | Read tok/s | Facts found | Reading for the next question |
|---|---|---|---|---|
| 7,932 | 6,293 ms | 1,238 | 5/5 | 168 ms |
| 31,698 | 26,838 ms | 1,176 | 5/5 | 183 ms |
| 64,150 | 56,502 ms | 1,133 | 5/5 | 183 ms |
| 129,054 | 126,771 ms | 1,017 | 5/5 | 185 ms |
| 193,958 | 210,016 ms | 923 | 5/5 | 205 ms |
| 242,636 | 281,775 ms | 861 | 5/5 | 210 ms |
