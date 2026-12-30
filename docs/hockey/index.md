# Hockey guide

```python
from espn_api.hockey import League

league = League(league_id=123456, year=2027, espn_s2="...", swid="...")
```

ESPN names hockey seasons after the year they end, so the 2026-27 season is `year=2027`. A **scoring period** is one day and a **matchup period** is one head-to-head matchup.

For every method and field, see the [League reference](league.md) and [Classes reference](models.md).

## Teams and players

```python
>>> league.standings()
[Team(Ice Cold), Team(Team 2), ...]
>>> team = league.teams[0]
>>> team.wins, team.losses, team.ties
(48, 30, 6)
>>> team.stats
{'G': 412.0, 'A': 690.0, 'PPP': 210.0, ...}

>>> player = team.roster[0]
>>> player.name, player.position, player.proTeam
('Connor McDavid', 'Center', 'Edmonton Oilers')
>>> player.eligibleSlots
['Center', 'Forward', 'Util', 'Bench', 'IR']
```

`player.stats` is keyed by a split name and the season, such as `'Total 2027'`, `'Last 7 2027'`, `'Last 15 2027'`, `'Last 30 2027'` or `'Projected 2027'`. Each entry holds a `total` stat line:

```python
>>> player.stats['Total 2027']['total']['G']
31.0
```

## Scoreboard and box scores

```python
>>> league.scoreboard()
[Matchup(Team(Ice Cold) 6.0 - 4.0 Team(Team 5)), ...]

>>> box = league.box_scores()                 # current matchup, up to today
>>> box[0].home_team, box[0].home_score, box[0].away_score
(Team(Ice Cold), 182.5, 160.0)
>>> box[0].home_lineup[0]
Player(Connor McDavid, points:24.5)
```

Choose a matchup or day with `matchup_period`, `scoring_period` and `matchup_total`, the same way as [basketball](../basketball/index.md#box-scores).

## Free agents and activity

```python
>>> league.free_agents(size=5, position="Goalie")
[Player(Joey Daccord), ...]
>>> league.recent_activity(size=5)[0].actions
[(Team(Ice Cold), 'FA ADDED', 'Joey Daccord'), (Team(Ice Cold), 'DROPPED', 'Petr Mrazek')]
```

Hockey positions are full names: `Center`, `Left Wing`, `Right Wing`, `Forward`, `Defense`, `Goalie`, `Util`.
