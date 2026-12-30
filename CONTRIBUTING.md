# Contributing

Corrections from masons, engineers, fire officials and parish treasurers help most. Open an issue and say which number, sheet or part is wrong and why. A source helps.

## Changing the design

1. Set up the project as described in [Code and rebuilding](docs/guide/08-code-and-rebuilding.md).
2. Change the source, not the output. Scripts write everything in `docs/`, plus `README.md` and `CAPABILITIES.md`.
3. Rebuild what your change touches.
4. Run `python -m pytest tests`, and `python tests/browser.py` if you changed the website.
5. Add a line to [CHANGELOG.md](CHANGELOG.md).

## House rules

- A new number needs a formula, a source or the word "estimate".
- New parts need a name, a group, a phase and a step.
- If a check fails, change the design. Don't loosen the check without saying why.
