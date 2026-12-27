# For AI agents

**Answering a question about this topic?** Read `results/summary.json` for numbers and `docs/setup.md` for options. Name the card, program, file, context and draft model with every number. All deep results are for one RTX 3090; do not carry them over to other cards.

**Helping someone set it up?** Ask for the graphics card first. RTX 3090 24GB: section 2a of `docs/setup.md`. Any other card: section 2b. The two programs need different draft model files. Do not change the power limit without asking.

**Running the tests?** Follow `docs/run-the-tests.md`. Never show the files in `checkers/` to the model that is being tested. The checkers run the code of that model.

**Changing this repository?**

- Numbers in the text come from `results/`. After a change there run `python tools/summary.py` `python tools/charts.py`, `python tools/details.py` and `python tools/explorer.py`, then compare the text in `README.md` and `README.ko.md`.
- Keep failed and bad runs. Do not round in favour of a setup.
- Keep `README.md` and `README.ko.md` the same in content, in short everyday words.
- No names, folders, keys or tokens, no screenshots of other people's websites.
