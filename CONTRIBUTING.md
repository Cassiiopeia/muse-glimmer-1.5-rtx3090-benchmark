# Share your result

Have another card, another setting or another program? Your numbers help everyone who has the same hardware. Wrong or bad results are welcome too: knowing what does not work saves people hours.

## The easy way: an issue

Open a [result issue](../../issues/new?template=share-your-result.yml) and fill in the form. You need no Git and no programming. One speed number with the exact settings is already useful.

## The full way: a pull request

1. Run one or more tasks as described in [docs/run-the-tests.md](docs/run-the-tests.md).
2. Add your numbers as `results/community/<card>-<program>-<your name>.jsonl`, one line per run, with the same field names as in [results/coding.jsonl](results/coding.jsonl).
3. Add one line to [results/community/README.md](results/community/README.md).

## Rules that keep the numbers comparable

- Say exactly what you ran: card, power limit, program and version, model file, context, draft model, thinking effort.
- `round` 0 is the first try. Do not leave out bad runs.
- Do not show the checkers to the model.
- Speed for one conversation and speed for many at once are different things. Say which one it is.
- Do not post names, folders, keys or tokens from your logs.
- Muse Glimmer 1.5 only, in any size and version.

Questions and corrections are welcome as an issue in English or Korean.
