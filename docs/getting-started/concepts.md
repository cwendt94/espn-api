# Key concepts

## The League object

Everything starts from a sport's `League`. When it's created it fetches the league settings, teams with rosters and schedules, the draft, and a map of player IDs to names. These are stored as attributes:

| Attribute | Description |
| --- | --- |
| `league.settings` | League settings (name, team count, playoff and waiver rules, scoring type and more). |
| `league.teams` | List of teams, sorted by team ID. |
| `league.draft` | List of draft picks (empty if the league hasn't drafted). |
| `league.members` | Raw member records from ESPN (owners' IDs and display names). |
| `league.player_map` | Two-way map: player ID to name, and name to player ID. |

Methods such as `box_scores()`, `free_agents()` and `recent_activity()` make a fresh request each time you call them.

## Weeks, scoring periods and matchup periods

ESPN uses two different clocks:

- A **scoring period** is the unit that points are recorded in. In football it's one NFL week. In basketball, hockey, baseball and WNBA it's usually **one day**.
- A **matchup period** is one head-to-head matchup. In football it's normally one week, but playoff matchups can span two weeks. In daily sports a matchup period covers many scoring periods.

The `League` keeps track of both:

| Attribute | Description |
| --- | --- |
| `current_week` | The current scoring period (capped at the final scoring period). In football this is the current fantasy week. |
| `currentMatchupPeriod` | The current matchup period. |
| `scoringPeriodId` | ESPN's latest scoring period, which can be past the end of the season. |
| `firstScoringPeriod`, `finalScoringPeriod` | First and last scoring periods of the season. |
| `nfl_week` | Football only: the current NFL week. |
| `previousSeasons` | Earlier seasons this league existed in. |

That's why football methods take a `week`, while basketball, hockey, baseball and WNBA methods take `matchup_period` and `scoring_period`.

## Past seasons

Pass any `year` to load a past season:

```python
league = League(league_id=123456, year=2015)
```

ESPN serves seasons before 2018 from a different endpoint, and espn-api picks the right one automatically. Some features rely on data ESPN only keeps for recent seasons and raise an exception for older years:

| Feature | Earliest season |
| --- | --- |
| `box_scores()` | 2019 |
| `free_agents()` | 2019 |
| `recent_activity()` | 2019 |

For older football seasons use `scoreboard()` instead of `box_scores()`.

## Refreshing data

The objects you get back are snapshots. To pick up new scores or roster moves:

- Call `league.refresh()` (football and baseball) to re-fetch settings and teams without reloading every player.
- Or call `league.fetch_league()` to reload everything.
- Methods like `box_scores()` always fetch fresh data.

## Lazy loading

Pass `fetch_league=False` to create a `League` without any network calls, then load it when you need it:

```python
league = League(league_id=123456, year=2026, fetch_league=False)
# ... later
league.fetch_league()
```
