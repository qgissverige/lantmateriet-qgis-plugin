# Contributing Guidelines

First off, thanks for considering to contribute to this project!

These are mostly guidelines, not rules. Use your best judgment, and feel free to propose changes to this document in a pull request.

## Git hooks

We use git hooks through [pre-commit](https://pre-commit.com/) to enforce and automatically check some "rules". Please install them (`uv run pre-commit install`) before to push any commit. This includes the [qgis-plugin-dev-tools](https://github.com/nlsfi/qgis-plugin-dev-tools) hooks, which keep translation (`.ts`) files up to date and normalize XML (`.ui`) files.

See the relevant configuration file: `.pre-commit-config.yaml`.

## Code Style

Make sure your code *roughly* follows [PEP-8](https://www.python.org/dev/peps/pep-0008/) and keeps things consistent with the rest of the code:

- docstrings: [sphinx-style](https://sphinx-rtd-tutorial.readthedocs.io/en/latest/docstrings.html#the-sphinx-docstring-format) is used to write technical documentation.
- formatting and sorted imports: [Ruff](https://docs.astral.sh/ruff/) is used to automatically format the code and sort imports without debate.
- static analysis: [flake8-qgis](https://github.com/qgis/flake8-qgis) is used to catch QGIS-specific mistakes.
