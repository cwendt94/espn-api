# Football League

```python
from espn_api.football import League

league = League(
    league_id: int,
    year: int,
    espn_s2: str = None,
    swid: str = None,
    fetch_league: bool = True,
    debug: bool = False,
)
```

| Parameter | Description |
| --- | --- |
| `league_id` | ESPN league ID. |
| `year` | Season to load. |
| `espn_s2`, `swid` | Cookies for [private leagues](../getting-started/private-leagues.md). |
| `fetch_league` | Load the league right away. When `False`, call `fetch_league()` yourself. |
| `debug` | Print every request and response. |

## Attributes

| Attribute | Type | Description |
| --- | --- | --- |
| `league_id` | `int` | League ID. |
| `year` | `int` | Season. |
| `settings` | [`Settings`](models.md#settings) | League settings. |
| `teams` | `list[`[`Team`](models.md#team)`]` | Teams, sorted by `team_id`. |
| `draft` | `list[`[`Pick`](models.md#pick)`]` | Draft picks in order. Empty before the draft. |
| `members` | `list[dict]` | Raw member records from ESPN. |
| `player_map` | `dict` | Player ID to name, and name to player ID. |
| `current_week` | `int` | Current fantasy week (capped at the final scoring period). |
| `nfl_week` | `int` | Current NFL week. |
| `currentMatchupPeriod` | `int` | Current matchup period. |
| `scoringPeriodId` | `int` | ESPN's latest scoring period. |
| `firstScoringPeriod`, `finalScoringPeriod` | `int` | First and last weeks of the fantasy season. |
| `previousSeasons` | `list[int]` | Earlier seasons of this league. |

## Loading and refreshing

### fetch_league

```python
def fetch_league() -> None
```

Loads settings, players, teams and the draft. Called for you unless `fetch_league=False`.

### refresh

```python
def refresh() -> None
```

Re-fetches teams, records and rosters without reloading every player. Use it instead of creating a new `League` each week.

### refresh_draft

```python
def refresh_draft(refresh_players: bool = False, refresh_teams: bool = False) -> None
```

Reloads the draft results. Pass `refresh_players=True` to reload the player list (useful when rookies were added) and `refresh_teams=True` to reload settings and rosters.

### load_roster_week

```python
def load_roster_week(week: int) -> None
```

Replaces every team's `roster` with the roster from the given week.

## Standings

### standings

```python
def standings() -> list[Team]
```

Teams ordered by final standing, or by playoff seed while the season is in progress.

### standings_weekly

```python
def standings_weekly(week: int) -> list[Team]
```

Standings as they were after `week`, worked out from each team's results. Division winners come first, then the rest of the field, and ties are broken using the league's `playoff_seed_tie_rule`:

| Tie rule | Order of tiebreakers |
| --- | --- |
| `TOTAL_POINTS_SCORED` | Win %, points for, head-to-head, division record, points against, coin flip |
| `H2H_RECORD` | Win %, head-to-head, points for, division record, points against, coin flip |
| `INTRA_DIVISION_RECORD` | Division record, head-to-head, win %, points for, points against, coin flip |

Before the first matchup period ends it returns `standings()`.

### power_rankings

```python
def power_rankings(week: int = None) -> list[tuple[str, Team]]
```

Power rankings for a week (defaults to the current week), calculated with two-step dominance from each team's wins, average score and margin of victory. Returns `(score, team)` tuples, best first. The score is a string such as `'70.85'`.

### Helpers

```python
def top_scorer() -> Team                       # most points for
def least_scorer() -> Team                     # fewest points for
def most_points_against() -> Team
def top_scored_week() -> tuple[Team, float]    # highest single-week score so far
def least_scored_week() -> tuple[Team, float]  # lowest single-week score so far
def get_team_data(team_id: int) -> Team | None
```

## Matchups

### box_scores

```python
def box_scores(week: int = None, player_team_cache: dict = None) -> list[BoxScore]
```

Live box scores for every matchup in `week` (defaults to the current week), with each team's lineup as [`BoxPlayer`](models.md#boxplayer) objects. Seasons from 2019 on.

| Parameter | Description |
| --- | --- |
| `week` | Week to load. A future week falls back to the current week. |
| `player_team_cache` | Optional dict of player ID to pro team ID. When looping over several weeks, pass the same dict every time so traded players show the right team in weeks they didn't play. It's updated in place. |

Returns a list of [`BoxScore`](models.md#boxscore).

### scoreboard

```python
def scoreboard(week: int = None) -> list[Matchup]
```

Basic scores for every matchup in a week, without lineups. Works for any season, so use it for years before 2019.

Returns a list of [`Matchup`](models.md#matchup).

## Players

### free_agents

```python
def free_agents(
    week: int = None,
    size: int = 50,
    position: str = None,
    position_id: int = None,
) -> list[BoxPlayer]
```

Free agents and players on waivers, most-owned first. Seasons from 2019 on.

| Parameter | Description |
| --- | --- |
| `week` | Week to project for. Defaults to the current week. |
| `size` | How many players to return. |
| `position` | `QB`, `RB`, `WR`, `TE`, `FLEX`, `D/ST`, `K`, `DT`, `DE`, `LB`, `DL`, `CB`, `S`, `DB`, `DP` or `HC`. |
| `position_id` | Raw ESPN slot ID to filter on, added to `position`. |

### player_info

```python
def player_info(name: str = None, playerId: int | list[int] = None) -> Player | list[Player] | None
```

Season stats for any player, rostered or not. Pass a `name` or a `playerId`. A list of IDs returns a list of players. Returns `None` when the name or ID isn't found. Players from `player_info` also have their `transactions` filled in.

## League activity

### recent_activity

```python
def recent_activity(size: int = 25, msg_type: str = None, offset: int = 0) -> list[Activity]
```

Recent adds, drops and trades from the league's activity feed. Needs a logged-in request; seasons from 2019 on.

| Parameter | Description |
| --- | --- |
| `size` | How many activity entries to return. |
| `msg_type` | `FA`, `WAIVER` or `TRADED` to filter. Leave empty for everything. |
| `offset` | Skip this many entries, for paging. |

Returns a list of [`Activity`](models.md#activity).

### transactions

```python
def transactions(
    scoring_period: int = None,
    types: set[str] = {"FREEAGENT", "WAIVER", "WAIVER_ERROR"},
    fill_trade_items: bool = False,
    player_ids: list[int] = None,
    fill_from: str = "week",
) -> list[Transaction]
```

ESPN's transaction log for one scoring period (defaults to the latest).

| Parameter | Description |
| --- | --- |
| `scoring_period` | Week to read. |
| `types` | Transaction types to include. Any of `DRAFT`, `FREEAGENT`, `WAIVER`, `WAIVER_ERROR`, `ROSTER`, `RETRO_ROSTER`, `FUTURE_ROSTER`, `TRADE_PROPOSAL`, `TRADE_ACCEPT`, `TRADE_DECLINE`, `TRADE_VETO`, `TRADE_UPHOLD`, `TRADE_ERROR`. An unknown type raises an exception. |
| `fill_trade_items` | ESPN usually returns other teams' accepted trades with no players listed. When `True`, espn-api fills those in from player cards. |
| `fill_from` | Which players to check when filling trades: `week` (rosters in that week), `roster` (current rosters) or `pool` (every rostered, free agent and waiver player). |
| `player_ids` | Check exactly these player IDs instead of using `fill_from`. |

Returns a list of [`Transaction`](models.md#transaction).

### offers_report

```python
def offers_report(week: int = None) -> list[Offer]
```

Every waiver and free agent bid for a week, including bids that failed or were outbid. Leave out `week` to get the whole season (one request per week). Bids are grouped by process time, and within each group the winning bid for a player comes first, followed by the other bids on that player.

Returns a list of [`Offer`](models.md#offer).

### message_board

```python
def message_board(msg_types: list[str] = None) -> list[dict]
```

Posts from the league message board as ESPN's raw dictionaries. Pass `msg_types` (for example `["trades", "announcements"]`) to filter by topic.
