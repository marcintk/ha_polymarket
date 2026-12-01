# Polymarket

![Example of the integration display](https://raw.githubusercontent.com/marcintk/ha_polymarket/main/docs/example.png)

[![hacs_badge][hacs-shield]][hacs] [![GitHub Release][releases-shield]][releases]
[![License][license-shield]][license] [![Downloads][downloads-shield]][releases]
[![Issues][issues-shield]][issues] [![PRs][prs-shield]][prs]
[![Last Commit][last-commit-shield]][commits]

[![Build and Test][ci-shield]][ci] [![Coverage][coverage-shield]][ci]
[![CodeQL][codeql-shield]][codeql] [![OpenSSF][scorecard-shield]][scorecard]
[![Socket.dev][socket-shield]][socket]

Bug or feature request? [Open an issue][new-issue].

## Summary

Home Assistant integration to generate top news from [Polymarket](https://polymarket.com/) events
and markets.

## Installation

### HACS (recommended)

Installs through the HACS custom repository and needs Home Assistant 2026.3.0 or newer.

1. In Home Assistant, open HACS, click the three-dot menu and select **Custom repositories**.
2. Add `https://github.com/marcintk/ha_polymarket` with category **Integration**.
3. Find **Polymarket** in HACS and download it.
4. Restart Home Assistant.
5. Add the `sensor:` YAML from [Configuration](#configuration) to `configuration.yaml`.
6. Restart Home Assistant again, a YAML-defined sensor needs a full restart.

### Manual

Copy the `custom_components/polymarket` folder from this repository to
`<config directory>/custom_components/polymarket/`, then restart Home Assistant.

## Configuration

Define scenes to be tracked and optional parameters in `configuration.yaml`.

```yaml
# Example of configuration.yaml
sensor:
  - platform: polymarket
    name: "Polymarket News"
    unique_id: polymarket_news
    refresh: 1
    limit: 5
    scenes:
      - name: general
      - name: nba
        tag_slug: nba
      - name: finance
        tag_slug: finance
      - name: politics
        tag_slug: politics
        exclude_tag_ids:
          - 972 # "slug": "tweets-markets"
```

The above will generate an entity with the id `sensor.polymarket_news` with top 5 news for the
active scene. Each scene is selected, one by one, and is visible between refreshes (1min).

```
# Example of sensor attributes:
Domain: polymarket
Scene: nba
Url: http://gamma-api.polymarket.com/events?ascending=false&order=volume24hr&active=true&closed=false&limit=5&tag_slug=nba
QueryCount: 1
QueryFailed: 0
Timestamp: December 22, 2025 at 7:23:30 PM
Events:
  - active: true
    closed: false
    title: Fed decision in January?
    icon: https://polymarket-upload.s3.us-east-2.amazonaws.com/jerome+powell+glasses1.png
    volume: 49242293.04171
    volume24hr: 3634550.5518089994
    liquidity: 4494011.05495
    endsAt: '2026-01-28T00:00:00Z'
    updatedAt: '2025-12-23T01:19:24.841245Z'
    markets:
      - active: true
        closed: false
        title: No change
        volume: 6282263.15538
        volume24hr: 389282.69055500027
        liquidity: 248776.7973
        winPrice: 80.5
        updatedAt: '2025-12-23T01:17:52.984363Z'
      - active: true
        closed: false
        title: 25 bps decrease
        volume: 5861592.061526
        volume24hr: 332687.5343679997
        liquidity: 363563.2119
        winPrice: 17.5
        updatedAt: '2025-12-23T01:18:45.160663Z'
  - ...
```

## Display

The entity can be displayed, for example, with use of
[button card](https://github.com/custom-cards/button-card).

## Releasing

Push a `vX.Y.Z` tag equal to the version in `manifest.json`. The release workflow creates a draft
release with `polymarket.zip`. Publish the draft, otherwise HACS cannot see it.

<!-- Reference links -->

[ci]: https://github.com/marcintk/ha_polymarket/actions/workflows/integration-build-and-test.yml
[ci-shield]:
  https://img.shields.io/github/actions/workflow/status/marcintk/ha_polymarket/integration-build-and-test.yml?branch=main&label=Build%20and%20Test
[codeql]: https://github.com/marcintk/ha_polymarket/security/code-scanning
[codeql-shield]:
  https://img.shields.io/github/actions/workflow/status/marcintk/ha_polymarket/codeql-analysis.yml?branch=main&label=CodeQL
[commits]: https://github.com/marcintk/ha_polymarket/commits/main
[coverage-shield]: https://img.shields.io/badge/coverage-100%25-brightgreen
[downloads-shield]:
  https://img.shields.io/github/downloads/marcintk/ha_polymarket/latest/polymarket.zip?label=downloads
[hacs]: https://hacs.xyz
[hacs-shield]: https://img.shields.io/badge/HACS-Custom-orange.svg
[issues]: https://github.com/marcintk/ha_polymarket/issues
[issues-shield]: https://img.shields.io/github/issues/marcintk/ha_polymarket
[last-commit-shield]: https://img.shields.io/github/last-commit/marcintk/ha_polymarket
[license]: https://github.com/marcintk/ha_polymarket/blob/main/LICENSE
[license-shield]: https://img.shields.io/github/license/marcintk/ha_polymarket.svg
[new-issue]: https://github.com/marcintk/ha_polymarket/issues/new
[prs]: https://github.com/marcintk/ha_polymarket/pulls
[prs-shield]: https://img.shields.io/github/issues-pr/marcintk/ha_polymarket
[releases]: https://github.com/marcintk/ha_polymarket/releases
[releases-shield]: https://img.shields.io/github/release/marcintk/ha_polymarket.svg
[scorecard]: https://securityscorecards.dev/viewer/?uri=github.com/marcintk/ha_polymarket
[scorecard-shield]:
  https://img.shields.io/ossf-scorecard/github.com/marcintk/ha_polymarket?label=OpenSSF&style=flat
[socket]: https://github.com/marcintk/ha_polymarket/blob/main/socket.yml
[socket-shield]: https://img.shields.io/badge/Socket.dev-Firewall%20%2B%20Scanning-fb3387.svg
