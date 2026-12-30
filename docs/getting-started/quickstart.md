# Quickstart

This page walks through the basics using football. Every sport works the same way; only the import and a few sport-specific methods change.

## 1. Find your league ID

Open your league on [fantasy.espn.com](https://fantasy.espn.com). The league ID is the `leagueId` number in the address bar:

```text
https://fantasy.espn.com/football/league?leagueId=123456
```

## 2. Create a League

```python
from espn_api.football import League

league = League(league_id=123456, year=2026)
```

Creating a `League` makes several requests to ESPN and loads the league settings, teams, rosters and draft. If the league is private, add your cookies:

```python
league = League(
    league_id=123456,
    year=2026,
    espn_s2="AEB...long string...",
    swid="{ABCD1234-...}",
)
```

See [Private leagues](private-leagues.md) for how to find `espn_s2` and `swid`.

!!! tip "Log in even for public leagues"
    `recent_activity()` and a few other features only return data for authenticated requests, so passing your cookies is a good habit even when the league is public.

## 3. Explore teams and players

```python
>>> league.teams
[Team(Team 1), Team(Team 2), Team(Gridiron Gang), ...]
>>> team = league.teams[0]
>>> team.team_name, team.wins, team.losses, team.points_for
('Team 1', 10, 3, 1472.5)
>>> team.roster[0]
Player(Travis Kelce)
>>> player = team.roster[0]
>>> player.position, player.proTeam, player.injuryStatus
('TE', 'KC', 'ACTIVE')
```

## 4. Look at this week's games

```python
>>> box_scores = league.box_scores()  # current week
>>> game = box_scores[0]
>>> game.home_team, game.home_score, game.away_team, game.away_score
(Team(Team 1), 104.36, Team(Team 4), 98.12)
>>> for player in game.home_lineup:
...     print(player.slot_position, player.name, player.points, player.projected_points)
```

## 5. Find free agents

```python
>>> league.free_agents(size=5, position="RB")
[Player(Jaylen Warren, points:0, projected:9.4), ...]
```

## Useful constructor options

| Argument | Default | What it does |
| --- | --- | --- |
| `league_id` | required | Your ESPN league ID. |
| `year` | required | Season to load, for example `2026`. Older seasons work too. |
| `espn_s2` | `None` | Cookie for private leagues. |
| `swid` | `None` | Cookie for private leagues, including the curly braces. |
| `fetch_league` | `True` | Set to `False` to create the object without making any requests; call `league.fetch_league()` when you are ready. |
| `debug` | `False` | Print every ESPN request and response. Handy when [reporting a bug](../help/troubleshooting.md). |

## Where to go next

- [Key concepts](concepts.md): weeks, scoring periods and matchup periods.
- The guide for your sport: [Football](../football/index.md), [Basketball](../basketball/index.md), [Baseball](../baseball/index.md), [Hockey](../hockey/index.md), [WNBA](../wnba/index.md).
