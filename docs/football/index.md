# Football guide

```python
from espn_api.football import League

league = League(league_id=123456, year=2026, espn_s2="...", swid="...")
```

This page shows common tasks. For every method and field, see the [League reference](league.md) and [Classes reference](models.md).

## Teams and standings

```python
>>> league.teams
[Team(Team 1), Team(Team 2), Team(Gridiron Gang), Team(The King), ...]
>>> league.standings()          # final standing, or playoff seed during the season
[Team(The King), Team(Team 1), ...]
>>> league.standings_weekly(8)  # standings as of week 8, with your league's tiebreakers
[Team(Team 1), Team(The King), ...]

>>> team = league.teams[0]
>>> team.wins, team.losses, team.ties
(10, 3, 0)
>>> team.points_for, team.points_against
(1472.5, 1301.84)
>>> team.streak_type, team.streak_length
('WIN', 3)
>>> team.playoff_pct
98.7
```

A team's season is held in three lists that share the same index, one entry per matchup:

```python
>>> for opponent, score, outcome, mov in zip(team.schedule, team.scores, team.outcomes, team.mov):
...     print(opponent.team_name, score, outcome, round(mov, 2))
Team 4 118.2 W 12.6
The King 96.4 L -20.1
...
```

`outcomes` uses `W`, `L`, `T`, or `U` for a matchup that hasn't been decided.

## League leaders

```python
>>> league.top_scorer()
Team(Team 8)
>>> league.least_scorer()
Team(Team 5)
>>> league.most_points_against()
Team(Team 2)
>>> league.top_scored_week()
(Team(The King), 219.74)
>>> league.least_scored_week()
(Team(Team 5), 41.48)
>>> league.power_rankings(week=13)
[('70.85', Team(Team 7)), ('65.20', Team(Team 1)), ...]
```

## Players

```python
>>> player = team.roster[0]
>>> player.name, player.position, player.proTeam, player.jersey
('Travis Kelce', 'TE', 'KC', '87')
>>> player.eligibleSlots
['WR/TE', 'TE', 'OP', 'BE', 'IR', 'RB/WR/TE']
>>> player.lineupSlot
'TE'
>>> player.total_points, player.avg_points, player.projected_total_points
(201.3, 14.38, 219.6)
>>> player.percent_owned, player.percent_started
(99.94, 97.12)
```

`player.stats` holds each week's points and stat lines, keyed by week (key `0` is the season total):

```python
>>> player.stats[3]
{'points': 14.57, 'breakdown': {'receivingReceptions': 6.0, 'receivingYards': 83.0, ...},
 'points_breakdown': {'receivingReceptions': 6.0, 'receivingYards': 8.3, ...},
 'avg_points': 0,
 'projected_points': 12.1, 'projected_breakdown': {...}, 'projected_points_breakdown': {...}, 'projected_avg_points': 0}
```

`breakdown` is the raw stat line (yards, catches, touchdowns); `points_breakdown` is how many fantasy points each stat was worth in your league.

Look up any player, rostered or not, by name or ID:

```python
>>> league.player_info("Bijan Robinson")
Player(Bijan Robinson)
>>> league.player_info(playerId=[4430807, 4362628])  # a list returns a list
[Player(Bijan Robinson), Player(Ja'Marr Chase)]
```

## Box scores

`box_scores()` returns live and projected points for every matchup in a week. It works for 2019 and later.

```python
>>> box_scores = league.box_scores(week=12)
>>> game = box_scores[0]
>>> game
Box Score(Team(Team 4) at Team(Team 1))
>>> game.home_score, game.home_projected, game.away_score, game.away_projected
(104.36, 110.2, 98.12, 101.9)
>>> game.is_playoff, game.matchup_type
(False, 'NONE')

>>> player = game.home_lineup[2]
>>> player
Player(Zach Ertz, points:15.1, projected:9.97)
>>> player.slot_position, player.pro_opponent, player.pro_pos_rank
('TE', 'GB', 3)
>>> player.game_played, player.on_bye_week
(100, False)
>>> player.points_breakdown
{'receivingReceptions': 7.0, 'receivingYards': 8.1, ...}
```

!!! tip "Looping over many weeks"
    ESPN reports a player's current pro team, not the team they played for in a past week. When you loop over several weeks, pass the same dict as `player_team_cache` each time so traded players keep the right team on their bye weeks:

    ```python
    cache = {}
    for week in range(1, league.current_week + 1):
        games = league.box_scores(week=week, player_team_cache=cache)
    ```

For seasons before 2019 use `scoreboard()`, which returns scores without lineups:

```python
>>> matchups = league.scoreboard(week=3)
>>> matchups[0]
Matchup(Team(Team 1), Team(Team 10))
>>> matchups[0].home_score, matchups[0].away_score
(89.2, 88.62)
```

## Free agents

```python
>>> league.free_agents(size=5)
[Player(James Cook, points:0, projected:13.2), ...]
>>> league.free_agents(size=5, position="QB")
>>> league.free_agents(week=10, position="FLEX")
```

Positions: `QB`, `RB`, `WR`, `TE`, `FLEX`, `D/ST`, `K`, and for IDP leagues `DT`, `DE`, `LB`, `DL`, `CB`, `S`, `DB`, `DP`, plus `HC` for head coach. Free agents come back as box players, so they include this week's opponent and projection.

## Draft

```python
>>> league.draft[:3]
[Pick(R:1 P:1, Bijan Robinson, Team(Team 2)), Pick(R:1 P:2, Ja'Marr Chase, Team(Team 6)), ...]
>>> pick = league.draft[0]
>>> pick.round_num, pick.round_pick, pick.playerName, pick.team
(1, 1, 'Bijan Robinson', Team(Team 2))
>>> pick.bid_amount, pick.keeper_status, pick.nominatingTeam  # auction and keeper leagues
(0, False, None)
```

After a draft finishes, call `league.refresh_draft(refresh_players=True, refresh_teams=True)` to load the picks and new rosters without creating a new `League`.

## Recent activity

`recent_activity()` returns adds, drops and trades as they appear in the league's activity feed. It needs a logged-in request and works for 2019 and later.

```python
>>> activity = league.recent_activity(size=25)
>>> activity[0].actions
[(Team(Sleepy Joe), 'DROPPED', Player(Ka'imi Fairbairn), 0), (Team(Sleepy Joe), 'WAIVER ADDED', Player(Ty Long), 4)]
>>> activity[0].date   # epoch milliseconds
1730460000000

>>> trades = league.recent_activity(msg_type="TRADED")
>>> trades[0].actions
[(Team(Team 2), 'TRADE_SENT', Player(Aaron Rodgers), 0), (Team(Team 1), 'TRADE_RECEIVED', Player(Aaron Rodgers), 0), ...]
```

Each action is a tuple of `(team, action, player, bid_amount)`. Filter with `msg_type="FA"`, `"WAIVER"` or `"TRADED"`, and page with `offset`.

## Transactions

`transactions()` reads ESPN's transaction log for one scoring period. It gives more detail than the activity feed, such as status, bid amount and the full list of players moved.

```python
>>> txns = league.transactions(scoring_period=5)
>>> txns[0]
Transaction(Team 1 WAIVER ADD Jaylen Warren, DROP Tyler Boyd)
>>> txn = txns[0]
>>> txn.type, txn.status, txn.bid_amount
('WAIVER', 'EXECUTED', 12)
>>> [(item.type, item.player) for item in txn.items]
[('ADD', 'Jaylen Warren'), ('DROP', 'Tyler Boyd')]
```

By default it returns `FREEAGENT`, `WAIVER` and `WAIVER_ERROR` transactions. Pass `types` to choose others, for example trades:

```python
>>> league.transactions(scoring_period=5, types={"TRADE_ACCEPT"}, fill_trade_items=True)
```

ESPN often leaves out the players in other teams' trades. With `fill_trade_items=True`, espn-api looks them up from player cards. See [`transactions()`](league.md#transactions) for the options.

## FAAB offers report

`offers_report()` lists every waiver or free agent bid, including failed and outbid ones, sorted by when they processed and by bid amount:

```python
>>> offers = league.offers_report(week=6)
>>> offers[0]
Offer(Date:2026-10-15 03:00:00, Player:4430807, Team:3, Result:Processed, Bid:21, Dropped:3116406)
>>> offers[1]
Offer(Date:2026-10-15 03:00:00, Player:4430807, Team:7, Result:Outbid, Bid:17)
```

Leave out `week` to get the whole season (one request per week).

## Settings

```python
>>> settings = league.settings
>>> settings.name, settings.team_count, settings.reg_season_count
('My League', 10, 14)
>>> settings.position_slot_counts
{'QB': 1, 'RB': 2, 'WR': 2, 'TE': 1, 'RB/WR/TE': 1, 'D/ST': 1, 'K': 1, 'BE': 7, 'IR': 1, ...}
>>> settings.roster_position_limits
{'QB': 4, 'RB': 8, 'WR': 8, 'TE': 3, 'K': 3, 'D/ST': 3}
>>> settings.scoring_format[:2]
[{'abbr': 'PY', 'label': 'Passing Yards', 'id': 3, 'points': 0.04}, {'abbr': 'PTD', 'label': 'TD Pass', 'id': 4, 'points': 4.0}]
>>> settings.faab, settings.acquisition_budget
(True, 100)
```

## Message board

```python
>>> league.message_board(msg_types=["trades", "announcements"])
[{...}, {...}]
```

Returns ESPN's raw message records as dictionaries.

## Keeping data current

```python
league.refresh()            # re-fetch settings and teams
league.load_roster_week(3)  # set every team's roster to what it was in week 3
```
