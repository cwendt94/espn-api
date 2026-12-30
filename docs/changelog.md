# Changelog

Highlights of each release. Full notes, with every pull request and contributor, are on the [GitHub releases page](https://github.com/cwendt94/espn-api/releases).

## 1.0.2 (unreleased)

- **Football:** `settings.roster_position_limits` maps each limit by its position ID, so leagues where ESPN leaves out or reorders positions get the right limits ([#734](https://github.com/cwendt94/espn-api/pull/734)).
- **Football:** `settings.position_slot_counts` maps lineup slots by slot ID, fixing slot counts for 2020 and 2021 leagues ([#732](https://github.com/cwendt94/espn-api/pull/732)).
- **Football:** new `settings.roster_position_limits` ([#723](https://github.com/cwendt94/espn-api/pull/723)).
- Looser `requests` and `idna` version ranges so espn-api installs alongside more packages ([#733](https://github.com/cwendt94/espn-api/pull/733)).

## 1.0.1 (2026-10-09)

- Bumped `urllib3` to 2.8.0 ([#721](https://github.com/cwendt94/espn-api/pull/721)).

## 1.0.0 (2026-10-02)

- **Football:** new `offers_report()` for FAAB bids ([#657](https://github.com/cwendt94/espn-api/pull/657)).
- **Baseball:** `transactions()`, rotisserie box scores (`RotoBoxScore`), stat splits and many new player fields ([#691](https://github.com/cwendt94/espn-api/pull/691)).
- **Football and basketball:** `transactions(fill_trade_items=True)` fills in players for other teams' trades ([#704](https://github.com/cwendt94/espn-api/pull/704)); transactions with missing items no longer fail ([#701](https://github.com/cwendt94/espn-api/pull/701)).
- **All sports:** `final_standing` falls back to ESPN's calculated final rank ([#672](https://github.com/cwendt94/espn-api/pull/672), [#689](https://github.com/cwendt94/espn-api/pull/689)).
- **WNBA:** added the Toronto Tempo and Portland Fire ([#695](https://github.com/cwendt94/espn-api/pull/695)).
- Leagues with no activity or message board history return empty lists instead of raising ([#705](https://github.com/cwendt94/espn-api/pull/705), [#717](https://github.com/cwendt94/espn-api/pull/717)).
- Moved development tooling to uv and formatted the codebase with Black.

## 0.46.0 (2026-03-23)

- `ESPNAccessDenied` is raised when a private league is loaded without cookies ([#655](https://github.com/cwendt94/espn-api/pull/655)).
- **Football:** `jersey` on players ([#664](https://github.com/cwendt94/espn-api/pull/664)); point breakdowns on `Player` and `BoxPlayer` ([#665](https://github.com/cwendt94/espn-api/pull/665)); `INTRA_DIVISION_RECORD` tiebreaker in `standings_weekly()` ([#666](https://github.com/cwendt94/espn-api/pull/666)); correct pro team for traded players ([#686](https://github.com/cwendt94/espn-api/pull/686)).
- **Baseball:** fixed player positions and the `free_agents()` position filter ([#687](https://github.com/cwendt94/espn-api/pull/687)).

## 0.45.0 (2025-05-08)

- **Football:** `transactions()` ([#642](https://github.com/cwendt94/espn-api/pull/642)) and 2018 season support ([#615](https://github.com/cwendt94/espn-api/pull/615)).
- **Basketball:** player news with `player_info(include_news=True)` ([#632](https://github.com/cwendt94/espn-api/pull/632)) and `expected_return_date` ([#630](https://github.com/cwendt94/espn-api/pull/630)).
- **Baseball:** `percent_owned` and `status` on players ([#643](https://github.com/cwendt94/espn-api/pull/643)).

## Earlier releases

See the [GitHub releases page](https://github.com/cwendt94/espn-api/releases) for 0.44 and earlier.
