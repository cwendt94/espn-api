# Basketball guide

```python
from espn_api.basketball import League

league = League(league_id=123456, year=2027, espn_s2="...", swid="...")
```

ESPN names basketball seasons after the year they end, so the 2026-27 season is `year=2027`.

In basketball a **scoring period** is one day and a **matchup period** is one head-to-head matchup (usually a week). See [Key concepts](../getting-started/concepts.md#weeks-scoring-periods-and-matchup-periods).

For every method and field, see the [League reference](league.md) and [Classes reference](models.md).

## Teams and standings

```python
>>> league.teams
[Team(Team 1), Team(Team 2), Team(Free Cash), ...]
>>> league.standings()
[Team(Free Cash), Team(Team 1), ...]
>>> team = league.teams[0]
>>> team.wins, team.losses, team.ties
(42, 30, 3)
>>> team.points_for, team.points_against
(5123.0, 4870.5)
>>> team.stats          # season category totals
{'PTS': 8912.0, 'REB': 3401.0, 'AST': 1950.0, ...}
>>> team.schedule[0]
Matchup(Team(Team 1), Team(Team 6))
```

## Players

```python
>>> player = team.roster[0]
>>> player.name, player.position, player.proTeam
('Damian Lillard', 'PG', 'MIL')
>>> player.eligibleSlots
['PG', 'G', 'G/F', 'UT', 'BE', 'IR']
>>> player.injuryStatus, player.expected_return_date
('OUT', datetime.date(2027, 1, 12))
>>> player.avg_points, player.total_points
(41.3, 1240.0)
>>> player.nine_cat_averages
{'PTS': 24.8, 'REB': 4.4, 'AST': 6.9, 'STL': 1.0, 'BLK': 0.3, '3PM': 3.2, 'FG%': 0.448, 'FT%': 0.912, 'TO': 2.8}
```

`player.stats` is keyed by split. Season-long splits are named after the year; daily entries use the scoring period number:

| Key | Contents |
| --- | --- |
| `'2027_total'` | Season to date |
| `'2027_projected'` | Season projection |
| `'2027_last_7'`, `'2027_last_15'`, `'2027_last_30'` | Recent form |
| `'45'` | A single day (scoring period 45) |

Each entry has `applied_total` and `applied_avg` (fantasy points), `total` and `avg` (stat lines such as `PTS`, `REB`, `FG%`), and for single days the `team` faced and the game `date`.

```python
>>> player.stats['2027_total']['avg']['PTS']
24.8
```

Get the latest news for a player:

```python
>>> player = league.player_info("Damian Lillard", include_news=True)
>>> player.news[0]
{'published': '2027-01-04T18:22:00Z', 'headline': '...', 'story': '...'}
```

## Box scores

`box_scores()` returns a list of box scores whose type depends on your league's scoring:

- **Head-to-head points:** `H2HPointsBoxScore` with `home_score`, `away_score` and projections.
- **Head-to-head categories / most categories:** `H2HCategoryBoxScore` with wins, losses, ties and per-category results.

```python
>>> box = league.box_scores()          # current matchup, up to today
>>> box[0].home_team, box[0].away_team
(Team(Team 1), Team(Free Cash))
>>> box[0].home_score, box[0].away_score      # points league
(280.0, 450.0)
>>> player = box[0].home_lineup[0]
>>> player
Player(Delon Wright, points:42.0)
>>> player.points_breakdown
{'PTS': 22.0, 'AST': 18.0, 'STL': 8.0, 'REB': 4.0, 'TO': -4.0, ...}
>>> player.slot_position, player.pro_opponent
('PG', 'NYK')
```

Choose what to load:

```python
league.box_scores(matchup_period=5)                      # all of matchup 5
league.box_scores(scoring_period=40)                     # one day
league.box_scores(matchup_period=5, scoring_period=38)   # one day inside matchup 5
league.box_scores(scoring_period=40, matchup_total=False)  # that day's points only
```

!!! note "Category leagues"
    In category leagues pass both `matchup_period` and `scoring_period` to load a past box score.

In a category league:

```python
>>> box = league.box_scores(matchup_period=5, scoring_period=38)
>>> box[0].home_wins, box[0].home_losses, box[0].home_ties
(5, 3, 1)
>>> box[0].home_stats['PTS']
{'value': 512.0, 'result': 'WIN'}
```

## Scoreboard

```python
>>> league.scoreboard()               # current matchup period
[Matchup(Team(Team 8) 5.5 - 3.5 Team(The King)), ...]
>>> m = league.scoreboard(matchupPeriod=3)[0]
>>> m.home_final_score, m.away_final_score, m.winner
(0.0, 0.0, 'HOME')
>>> m.home_team_cats['PTS']
{'score': 520.0, 'result': 'WIN'}
```

## Free agents

```python
>>> league.free_agents(size=5)
[Player(Jonas Valanciunas), Player(Thaddeus Young), ...]
>>> league.free_agents(size=5, position="PF")
```

Positions: `PG`, `SG`, `SF`, `PF`, `C`, `G`, `F`, `SG/SF`, `G/F`, `PF/C`, `F/C`, `UT`.

## Activity and transactions

```python
>>> activity = league.recent_activity(size=10)
>>> activity[0].actions
[(Team(Team 1), 'FA ADDED', 'Max Strus', ''), (Team(Team 1), 'DROPPED', 'Kyle Anderson', '')]
>>> league.recent_activity(include_moved=True)   # also show lineup moves
>>> league.recent_activity(msg_type="TRADED")

>>> league.transactions(scoring_period=40)
[Transaction(Team 1 FREEAGENT ADD Max Strus, DROP Kyle Anderson), ...]
```

`transactions()` takes the same options as in football, including `fill_trade_items` for trades. See [`transactions()`](league.md#transactions).

## Draft and settings

```python
>>> league.draft[0]
Pick(R:1 P:1, Nikola Jokic, Team(Team 3))
>>> league.settings.scoring_type
'H2H_CATEGORY'
>>> league.settings.team_count, league.settings.playoff_team_count
(12, 6)
```
