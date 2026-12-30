# WNBA guide

```python
from espn_api.wbasketball import League

league = League(league_id=123456, year=2026, espn_s2="...", swid="...")
```

The WNBA package is `espn_api.wbasketball`. A **scoring period** is one day and a **matchup period** is one head-to-head matchup.

For every method and field, see the [League reference](league.md) and [Classes reference](models.md).

## Teams and players

```python
>>> league.standings()
[Team(Hoop Dreams), Team(Team 2), ...]
>>> team = league.teams[0]
>>> team.wins, team.losses
(14, 6)

>>> player = team.roster[0]
>>> player.name, player.position, player.proTeam
("A'ja Wilson", 'F/C', 'LV')
>>> player.total_points, player.avg_points
(1210.0, 48.4)
```

`player.stats` is keyed by split: the season year (`'2026'`), `'2026_projected'`, `'2026_last_7'`, `'2026_last_15'` and `'2026_last_30'`. Each entry has `applied_total`, `applied_avg`, `total` and `avg`:

```python
>>> player.stats['2026']['avg']['PTS']
26.9
```

## Scoreboard and box scores

```python
>>> league.scoreboard()
[Matchup(Team(Hoop Dreams), Team(Team 4)), ...]

>>> box = league.box_scores()
>>> box[0].home_score, box[0].away_score
(512.0, 488.5)
>>> box[0].home_lineup[0]
Player(A'ja Wilson, points:61.0)
```

Choose a matchup or day with `matchup_period`, `scoring_period` and `matchup_total`, the same way as [basketball](../basketball/index.md#box-scores).

## Free agents and activity

```python
>>> league.free_agents(size=5, position="G")
[Player(Natisha Hiedeman), ...]
>>> league.recent_activity(size=5)[0].actions
[(Team(Hoop Dreams), 'FA ADDED', 'Natisha Hiedeman'), (Team(Hoop Dreams), 'DROPPED', 'Jordin Canada')]
```

Positions: `G`, `F`, `C`, `F/C`, `UTIL`.
