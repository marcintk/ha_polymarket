# ha-polymarket

Python 3.14 | pytest + pytest-cov | ruff | mutmut | HACS integration

## Tooling

Setup, once per clone: `mise install`, then `mise run setup` (installs dependencies and enables the
git hooks). `mise tasks ls` lists every task.

Done means `mise run ci` is green: lint and the 100% coverage gate from `pyproject.toml`.
`mise run test` runs the same suite without the gate, so it can pass while CI fails.

Git hooks (`.githooks/`): `pre-commit` refuses commits on `main`; `pre-push` runs `check`.

Mutation testing: `mise run mutate` runs mutmut over `custom_components/polymarket` (slow; runs
weekly in CI). `mise run mutate-summary` prints the last report summary.

Release: a tag `v*.*.*` must equal the version in `manifest.json` and be greater than the previous
tag. `mise run package` builds the HACS zip; the release workflow creates a draft release.

## Tests

- `tests/` has one test file per module under `custom_components/polymarket`, plus repo-config tests
  (workflows, mise, git hooks, docs, packaging).
- Home Assistant test notes: import `homeassistant` before `voluptuous`; a real `HomeAssistant`
  needs `homeassistant.helpers.frame.async_setup` called first.

## Known debt

- Production code in `custom_components/polymarket` is excluded from some lint rules through
  per-file ignores in `pyproject.toml`.
- mypy (`typecheck`) is outside `check` and `ci` until production code passes it.
- `ruff format` is not enforced.
