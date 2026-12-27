# Run the tests yourself

You need Python 3.12, `pip install playwright matplotlib` and Google Chrome.

1. Copy one task into an empty folder as `TASK.md`: [sheet](../tasks/sheet.md), [kv](../tasks/kv.md), [bugs](../tasks/bugs.md) with the files in [tasks/bugs](../tasks/bugs), [todo](../tasks/todo.md) or [booking](../tasks/booking).
2. Ask your model to read `TASK.md` and do it. Do not show it the checkers.
3. Check the result:

```text
python checkers/check_code.py sheet path/to/folder
python checkers/check_code.py kv path/to/folder
python checkers/check_code.py bugs path/to/folder
python checkers/check_todo.py path/to/index.html todo.png
python checkers/check_booking.py path/to/booking.html booking.png
```

Every check prints an empty text when it passed, or what went wrong. The checkers run the code of the model, so use a sandbox if you do not trust it.

4. Give the model only the failed checks and let it fix them, at most twice. That is how our numbers were made.

`python tools/charts.py` draws the charts again from the files in [results](../results).

## What is in the results

| File | Content |
|---|---|
| `coding.jsonl` | The six hard coding tasks. `round` 0 is the first try |
| `screens.jsonl` | Screens built from a description or a screenshot |
| `conversation.jsonl` | Eight requests in a row, and feedback by a leading model |
| `lead_and_workers.jsonl` | Opus as the lead with one or two Muse workers |
| `speed_llamacpp.jsonl`, `speed_turbowin.jsonl` | Speed tests |
| `effort_and_power_no_draft.jsonl` | Thinking effort and power limits without a draft model |
| `pictures.jsonl` | Time to read a screenshot |
| `omp_and_pi.jsonl` | The coding tasks in two coding tools |
| `skills.jsonl` | Does the model open the right skill by itself in omp or Pi |
| `hardware_every_5s.csv` | Power, temperature, graphics memory and RAM of the whole PC |

Some screen tests used screenshots of public websites. Those pictures are not included.
