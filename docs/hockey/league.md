# Hockey League

```python
from espn_api.hockey import League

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
| `settings` | `Settings` | League settings, with the shared fields listed under [football Settings](../football/models.md#settings) (not `scoring_format`, `position_slot_counts` or `roster_position_limits`). |
| `teams` | `list[`[`Team`](models.md#team)`]` | Teams, sorted by `team_id`. |
| `draft` | `list[`[`Pick`](../football/models.md#pick)`]` | Draft picks in order. |
| `members`, `player_map` | `list`, `dict` | Raw member records; player ID to name and back. |
| `current_week` | `int` | Current scoring period (day). |
| `currentMatchupPeriod` | `int` | Current matchup period. |
| `matchup_ids` | `dict` | Scoring periods in each matchup period. |
| `scoringPeriodId`, `firstScoringPeriod`, `finalScoringPeriod`, `previousSeasons` | | As in [Key concepts](../getting-started/concepts.md). |

## Methods

```python
def fetch_league() -> None
def standings() -> list[Team]
def get_team_data(team_id: int) -> Team | None
def scoreboard(matchupPeriod: int = None) -> list[Matchup]
def box_scores(matchup_period: int = None, scoring_period: int = None, matchup_total: bool = True) -> list[BoxScore]
def free_agents(week: int = None, size: int = 50, position: str = None, position_id: int = None) -> list[Player]
def recent_activity(size: int = 25, msg_type: str = None, offset: int = 0) -> list[Activity]
```

| Method | Notes |
| --- | --- |
| `scoreboard()` | Every matchup in a matchup period (defaults to the current one). |
| `box_scores()` | Seasons from 2019 on. Arguments work like [basketball's `box_scores()`](../basketball/league.md#box_scores). |
| `free_agents()` | Seasons from 2019 on. `position` is a full name such as `Goalie`. `week` is a scoring period. |
| `recent_activity()` | Seasons from 2019 on. `msg_type` is `FA`, `WAIVER` or `TRADED`. |

Hockey doesn't have `player_info()`, `transactions()` or `refresh()` yet.
