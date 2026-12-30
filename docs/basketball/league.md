# Basketball League

```python
from espn_api.basketball import League

league = League(
    league_id: int,
    year: int,
    espn_s2: str = None,
    swid: str = None,
    fetch_league: bool = True,
    debug: bool = False,
)
```

The parameters work the same as in [football](../football/league.md). `year` is the year the season ends.

## Attributes

| Attribute | Type | Description |
| --- | --- | --- |
| `league_id`, `year` | `int` | League ID and season. |
| `settings` | [`Settings`](models.md#settings) | League settings. |
| `teams` | `list[`[`Team`](models.md#team)`]` | Teams, sorted by `team_id`. |
| `draft` | `list[`[`Pick`](models.md#pick)`]` | Draft picks in order. |
| `members` | `list[dict]` | Raw member records. |
| `player_map` | `dict` | Player ID to name, and name to player ID. |
| `current_week` | `int` | Current scoring period (day). |
| `currentMatchupPeriod` | `int` | Current matchup period. |
| `scoringPeriodId`, `firstScoringPeriod`, `finalScoringPeriod` | `int` | Scoring period bounds. |
| `matchup_ids` | `dict` | Scoring periods (as strings) in each matchup period, for example `{1: ['1', '2', ..., '7']}`. |
| `previousSeasons` | `list[int]` | Earlier seasons of this league. |

## Methods

### fetch_league

```python
def fetch_league() -> None
```

Loads settings, players, teams and the draft, and picks the box score class for the league's scoring type.

### standings

```python
def standings() -> list[Team]
```

Teams by final standing, or by playoff seed during the season.

### get_team_data

```python
def get_team_data(team_id: int) -> Team | None
```

### scoreboard

```python
def scoreboard(matchupPeriod: int = None) -> list[Matchup]
```

Every matchup in a matchup period (defaults to the current one). Returns a list of [`Matchup`](models.md#matchup).

### box_scores

```python
def box_scores(
    matchup_period: int = None,
    scoring_period: int = None,
    matchup_total: bool = True,
) -> list[H2HPointsBoxScore] | list[H2HCategoryBoxScore]
```

Box scores with lineups. Seasons from 2019 on.

| Arguments passed | What you get |
| --- | --- |
| Neither | The current matchup, up to today. |
| `matchup_period` only | That whole matchup, across all its days. |
| `scoring_period` only | That single day, within its matchup. |
| Both | That day within that matchup. Needed for past box scores in category leagues. |

With `matchup_total=True` (the default) scores and player points are totals for the matchup so far. With `matchup_total=False` they cover only the selected scoring period.

Returns [`H2HPointsBoxScore`](models.md#h2hpointsboxscore) for points leagues and [`H2HCategoryBoxScore`](models.md#h2hcategoryboxscore) for category and most-categories leagues.

### free_agents

```python
def free_agents(
    week: int = None,
    size: int = 50,
    position: str = None,
    position_id: int = None,
) -> list[Player]
```

Free agents and players on waivers, most-owned first. `week` is a scoring period. `position` is one of `PG`, `SG`, `SF`, `PF`, `C`, `G`, `F`, `SG/SF`, `G/F`, `PF/C`, `F/C`, `UT`. Seasons from 2019 on.

### player_info

```python
def player_info(
    name: str = None,
    playerId: int | list[int] = None,
    include_news: bool = False,
) -> Player | list[Player] | None
```

Look up any player by name or ID. A list of IDs returns a list. With `include_news=True` each player's `news` is filled with recent ESPN headlines (one extra request per player).

### recent_activity

```python
def recent_activity(
    size: int = 25,
    msg_type: str = None,
    offset: int = 0,
    include_moved: bool = False,
) -> list[Activity]
```

Recent adds, drops and trades. `msg_type` is `FA`, `WAIVER` or `TRADED`. With `include_moved=True` lineup moves are included as `MOVED` actions with the new position. Needs a logged-in request; seasons from 2019 on.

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

ESPN's transaction log for one scoring period. The options are the same as [football's `transactions()`](../football/league.md#transactions).
