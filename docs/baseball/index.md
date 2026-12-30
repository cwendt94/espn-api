# Baseball guide

```python
from espn_api.baseball import League

league = League(league_id=123456, year=2026, espn_s2="...", swid="...")
```

In baseball a **scoring period** is one day and a **matchup period** is one head-to-head matchup. espn-api supports head-to-head points, head-to-head categories and rotisserie leagues.

For every method and field, see the [League reference](league.md) and [Classes reference](models.md).

## Teams and standings

```python
>>> league.standings()
[Team(Bronx Bombers), Team(Team 2), ...]
>>> team = league.teams[0]
>>> team.wins, team.losses, team.ties
(68, 52, 10)
>>> team.home_wins, team.away_wins, team.division_wins
(35, 33, 12)
>>> team.points           # roto points in rotisserie leagues
0
>>> team.schedule[0]
Matchup(Team(Bronx Bombers), Team(Team 4))
```

## Players

```python
>>> player = team.roster[0]
>>> player.name, player.position, player.proTeam
('Shohei Ohtani', 'DH', 'LAD')
>>> player.eligibleSlots
['DH', 'UTIL', 'P', 'SP', 'BE', 'IL']
>>> player.injuryStatus, player.status
('ACTIVE', 'ONTEAM')
>>> player.percent_owned, player.adp, player.auction_value
(100.0, 1.4, 61.2)
>>> player.keeper_value, player.lineup_locked
(55, False)
```

Stats come in two shapes:

- `player.stats`: the season (`0`) and single-day box score entries, keyed by scoring period, each with `points`, `breakdown` and, where available, `projected_points` and `projected_breakdown`.
- `player.stats_splits`: every split ESPN returned, grouped by name: `season`, `last_7`, `last_15`, `last_30` and `box_score`.

```python
>>> player.stats[0]['breakdown']['HR']
42.0
>>> player.stats_splits['last_7']
{0: {'points': 31.0, 'breakdown': {'AB': 26.0, 'H': 9.0, 'HR': 3.0, ...}}}
```

Pitching stats are left off batters and batting stats are left off pitchers. Two-way players keep both.

`player_info()` fetches the recent splits (last 7, 15 and 30 days) as well as the season:

```python
>>> league.player_info("Aaron Judge")
Player(Aaron Judge)
```

## Box scores

The box score type depends on the league's scoring:

| Scoring type | Class | What it holds |
| --- | --- | --- |
| `H2H_POINTS` | `H2HPointsBoxScore` | Scores, projections and lineups for both teams. |
| `H2H_CATEGORY` | `H2HCategoryBoxScore` | Category wins, losses, ties and per-category results. |
| `ROTO` | `RotoBoxScore` | No home or away team: every team's category stats and ranks for the period. |

```python
# Head-to-head points
>>> box = league.box_scores()
>>> box[0].home_team, box[0].home_score, box[0].away_score
(Team(Bronx Bombers), 142.0, 118.5)

# Head-to-head categories
>>> box[0].home_stats['HR']
{'value': 12.0, 'result': 'WIN'}

# Rotisserie
>>> roto = league.box_scores()[0]
>>> roto.teams[0]['team'], roto.teams[0]['total_points']
(Team(Bronx Bombers), 87.5)
>>> roto.teams[0]['stats']['ERA']
{'score': 3.12, 'rank': 9.0}
```

Pick a matchup or day with `matchup_period` and `scoring_period`, the same way as [basketball](../basketball/index.md#box-scores).

## Free agents

```python
>>> league.free_agents(size=10, position="SP")
[Player(Bryce Miller), ...]
```

Positions: `C`, `1B`, `2B`, `3B`, `SS`, `OF`, `2B/SS`, `1B/3B`, `IF`, `LF`, `CF`, `RF`, `DH`, `UTIL`, `P`, `SP`, `RP`.

## Activity and transactions

```python
>>> league.recent_activity(size=5)[0].actions
[(Team(Team 2), 'FA ADDED', 'Bryce Miller'), (Team(Team 2), 'DROPPED', 'Luis Severino')]

>>> league.transactions(types={"WAIVER", "FREEAGENT"}, scoring_period=60)
[Transaction(Team 2 FREEAGENT ADD Bryce Miller, DROP Luis Severino), ...]
```

In baseball `transactions()` returns every transaction type unless you pass `types`.

## Settings and refreshing

```python
>>> league.settings.position_slot_counts
{'C': 1, '1B': 1, '2B': 1, '3B': 1, 'SS': 1, 'OF': 3, 'UTIL': 1, 'SP': 5, 'RP': 3, 'BE': 3, 'IL': 2, ...}
>>> league.scoring_type
'H2H_CATEGORY'

>>> league.refresh()             # re-fetch teams without reloading players
>>> league.load_roster_week(40)  # rosters as of scoring period 40
```
