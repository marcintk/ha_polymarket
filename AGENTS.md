# ha-polymarket

Python 3.14 | pytest + pytest-cov | ruff | mutmut | HACS integration

## Tooling

Setup, once per clone: `mise install`, then `mise run setup` (installs dependencies and enables the
git hooks). `mise tasks ls` lists every task.

Done means `mise run check` is green: lint (ruff check, ruff format and prettier for markdown, no
writes), mypy and the 100% coverage gate from `pyproject.toml`. `mise run test` runs the same suite
without the gate, so it can pass while CI fails.

Git hooks (`.githooks/`): `pre-commit` refuses commits on `main` and lints staged code and markdown;
`pre-push` runs `check` (lint, mypy and coverage). They only check; after a failure run
`mise run fix` and `mise run format-md`, then re-stage.

Mutation testing: `mise run mutate` runs mutmut over `custom_components/polymarket` (slow; runs
weekly in CI). `mise run mutate-summary` prints the last report summary.

CI installs dependencies through Socket Firewall (`.github/actions/socket-firewall`, policy in
`socket.yml`) and appends the coverage table to the job summary.

Release: a tag `v*.*.*` must equal the version in `manifest.json` and be greater than the previous
tag. `mise run package` builds the HACS zip; the release workflow creates a draft release.

## Tests

- `tests/unit/` has one test file per module under `custom_components/polymarket`; `tests/scripts/`
  has the tests of `scripts/`; `tests/repo/` has the repo-config tests (workflows, git hooks, docs,
  packaging).
- Home Assistant test notes: import `homeassistant` before `voluptuous`; a real `HomeAssistant`
  needs `homeassistant.helpers.frame.async_setup` called first.
