# Hockey classes

## Team

| Attribute | Type | Description |
| --- | --- | --- |
| `team_id` | `int` | Team ID. |
| `team_abbrev`, `team_name` | `str` | Abbreviation and name. |
| `division_id`, `division_name` | `int`, `str` | Division. |
| `owners` | `list[dict]` | Owner records. |
| `logo_url` | `str` | Team logo URL. |
| `wins`, `losses`, `ties` | `int` | Season record. |
| `standing`, `final_standing` | `int` | Playoff seed and final place. |
| `stats` | `dict` | Season stat totals, or `None`. |
| `roster` | `list[`[`Player`](#player)`]` | Current roster. |
| `schedule` | `list[`[`Matchup`](#matchup)`]` | Matchups. |
| `year` | `int` | Season. |

## Player

| Attribute | Type | Description |
| --- | --- | --- |
| `name` | `str` | Full name. |
| `playerId` | `int` | ESPN player ID. |
| `position` | `str` | Main position, such as `Center` or `Goalie`. |
| `eligibleSlots` | `list[str]` | Lineup slots the player can fill. |
| `lineupSlot` | `str` | Current slot on a fantasy roster. |
| `proTeam` | `str` | NHL team name, such as `Edmonton Oilers`. |
| `acquisitionType` | `str` | How the player was acquired. |
| `injuryStatus`, `injured` | `str`, `bool` | Injury status. |
| `stats` | `dict` | Stats by split, such as `{'Total 2027': {'total': {'G': 31.0, 'A': 48.0, ...}}}`. |

## BoxPlayer

A player in a box score lineup. Has every [`Player`](#player) attribute plus:

| Attribute | Type | Description |
| --- | --- | --- |
| `slot_position` | `str` | Lineup slot. |
| `points` | `float` | Fantasy points. |
| `points_breakdown` | `dict` | Points or stats by category. |
| `pro_opponent` | `str` | NHL opponent, or `'None'`. |
| `game_played` | `int` | `100` once the game has finished, otherwise `0`. |

## BoxScore

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams. `away_team` is `0` on a bye. |
| `home_score`, `away_score` | `float` | Scores. |
| `home_projected`, `away_projected` | `float` | Projected scores, or `-1`. |
| `home_lineup`, `away_lineup` | `list[`[`BoxPlayer`](#boxplayer)`]` | Players. |
| `winner` | `str` | `HOME`, `AWAY` or `UNDECIDED`. |

## Matchup

Same fields as the [basketball Matchup](../basketball/models.md#matchup): `home_team`, `away_team`, `home_final_score`, `away_final_score`, `home_team_live_score`, `away_team_live_score`, `home_team_cats`, `away_team_cats` and `winner`.

## Activity

| Attribute | Type | Description |
| --- | --- | --- |
| `date` | `int` | Epoch milliseconds. |
| `actions` | `list[tuple]` | Each action is `(team, action, player_name)`, where `action` is `FA ADDED`, `WAIVER ADDED`, `DROPPED` or `TRADED`. |

## Record

`espn_api.hockey.Record` holds a win-loss record with `wins`, `losses`, `ties`, `points_for`, `points_against` and `games_back`. Two records can be added together with `+`, and `get_standing_str()` returns a readable summary.
