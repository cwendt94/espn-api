# Baseball League

```python
from espn_api.baseball import League

league = League(
    league_id: int,
    year: int,
    espn_s2: str = None,
    swid: str = None,
    fetch_league: bool = True,
    debug: bool = False,
)
```

The parameters work the same as in [football](../football/league.md).

## Attributes

| Attribute | Type | Description |
| --- | --- | --- |
| `league_id`, `year` | `int` | League ID and season. |
| `settings` | [`Settings`](models.md#settings) | League settings. |
| `scoring_type` | `str` | `H2H_POINTS`, `H2H_CATEGORY` or `ROTO`. |
| `teams` | `list[`[`Team`](models.md#team)`]` | Teams, sorted by `team_id`. |
| `draft` | `list[`[`Pick`](../football/models.md#pick)`]` | Draft picks in order. |
| `members` | `list[dict]` | Raw member records. |
| `player_map` | `dict` | Player ID to name, and name to player ID. |
| `current_week` | `int` | Current scoring period (day). |
| `currentMatchupPeriod` | `int` | Current matchup period. |
| `scoringPeriodId`, `firstScoringPeriod`, `finalScoringPeriod` | `int` | Scoring period bounds. |
| `previousSeasons` | `list[int]` | Earlier seasons of this league. |

## Methods

### fetch_league / refresh

```python
def fetch_league() -> None
def refresh() -> None
```

`fetch_league()` loads settings, players, teams and the draft. `refresh()` reloads settings and teams without the player list.

### load_roster_week

```python
def load_roster_week(week: int) -> None
```

Replaces every team's `roster` with the roster from that scoring period.

### standings / get_team_data

```python
def standings() -> list[Team]
def get_team_data(team_id: int) -> Team | None
```

### scoreboard

```python
def scoreboard(matchupPeriod: int = None) -> list[Matchup]
```

Every matchup in a matchup period (defaults to the current one).

### box_scores

```python
def box_scores(matchup_period: int = None, scoring_period: int = None) -> list[BoxScore]
```

Box scores for a matchup or scoring period. Seasons from 2019 on. Returns [`H2HPointsBoxScore`](models.md#h2hpointsboxscore), [`H2HCategoryBoxScore`](models.md#h2hcategoryboxscore) or [`RotoBoxScore`](models.md#rotoboxscore) depending on `scoring_type`.

### free_agents

```python
def free_agents(
    week: int = None,
    size: int = 50,
    position: str = None,
    position_id: int = None,
) -> list[Player]
```

Free agents and players on waivers, most-owned first. Seasons from 2019 on. See the [guide](index.md#free-agents) for positions.

### player_info

```python
def player_info(name: str = None, playerId: int | list[int] = None) -> Player | list[Player] | None
```

Look up players by name or ID, including their last 7, 15 and 30 day splits.

### recent_activity

```python
def recent_activity(size: int = 25, msg_type: str = None, offset: int = 0) -> list[Activity]
```

Recent adds, drops and trades. `msg_type` is `FA`, `WAIVER` or `TRADED`. Seasons from 2019 on.

### transactions

```python
def transactions(
    types: set[str] = None,
    scoring_period: int = None,
    fill_trade_items: bool = False,
    player_ids: list[int] = None,
    fill_from: str = "week",
) -> list[Transaction]
```

ESPN's transaction log for one scoring period. Unlike the other sports, `types` comes first and defaults to **every** transaction type. An unknown type raises `ValueError`. The trade options work as in [football](../football/league.md#transactions).
