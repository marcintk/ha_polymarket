# Security Policy

## Automated Scanning

This repo runs several automated checks against every push and pull request:

- **[CodeQL](https://github.com/marcintk/ha_polymarket/security/code-scanning)** — static analysis
  of the Python source.
- **[OSSF Scorecard](https://securityscorecards.dev/viewer/?uri=github.com/marcintk/ha_polymarket)**
  — scores the repo's supply-chain hygiene (branch protection, action pinning, CI hardening).
- **[Dependabot](https://github.com/marcintk/ha_polymarket/security/dependabot)** — weekly update
  PRs for vulnerable pip and GitHub Actions dependencies.
- **[Socket](https://socket.dev)** — scans `requirements_test_all.txt` changes on every PR for
  malware, typosquats, and other supply-chain risks in new or changed dependencies, and its Firewall
  (`sfw`) gates `pip install` in CI so a malicious package can't install even between Dependabot's
  weekly runs. Repo policy is checked in at
  [`socket.yml`](https://github.com/marcintk/ha_polymarket/blob/main/socket.yml).
- **Mutation testing** — a weekly scheduled workflow runs mutation tests against the integration to
  check that the test suite actually catches regressions.

## Supported Versions

Only the latest published release is supported. Security fixes are released as a new version, not
backported; upgrade older versions via HACS.

## Reporting a Vulnerability

Please **do not** open a public issue for security vulnerabilities. Report them privately through
[GitHub Security Advisories](https://github.com/marcintk/ha_polymarket/security/advisories/new)
(Security tab, then **Report a vulnerability**) and include steps to reproduce, the affected
version(s), and the potential impact.

If you're unable to use GitHub Security Advisories, open a regular issue asking for a private
contact channel and avoid describing the vulnerability publicly.

You should expect an initial response within a week. This is a hobby project maintained in spare
time, so please be patient. If the report is accepted, a fix will be released and credited in the
release notes; if declined, you'll get an explanation why.

## Scope

This project is a Home Assistant custom integration (Python, installed via HACS) that fetches
Polymarket event data and exposes it as `sensor.*` entities. It does not handle user credentials.
Relevant reports include (non-exhaustively) handling of untrusted data returned by the Polymarket
API, supply-chain issues in the build/release pipeline, and dependency vulnerabilities.
