# WNBA classes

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

## Player

| Attribute | Type | Description |
| --- | --- | --- |
| `name` | `str` | Full name. |
| `playerId` | `int` | ESPN player ID. |
| `position` | `str` | Main position, such as `G` or `F/C`. |
| `eligibleSlots` | `list[str]` | Lineup slots the player can fill. |
| `lineupSlot` | `str` | Current slot on a fantasy roster. |
| `proTeam` | `str` | WNBA team abbreviation. |
| `acquisitionType` | `str` | How the player was acquired. |
| `injuryStatus`, `injured` | `str`, `bool` | Injury status. |
| `total_points`, `avg_points` | `float` | Season fantasy points and average. |
| `projected_total_points`, `projected_avg_points` | `float` | Projected season points and average. |
| `stats` | `dict` | Stats by split; see the [guide](index.md#teams-and-players). |

## BoxPlayer

A player in a box score lineup. Has every [`Player`](#player) attribute plus `slot_position`, `points`, `points_breakdown`, `pro_opponent` and `game_played`, as described for the [basketball BoxPlayer](../basketball/models.md#boxplayer).

## BoxScore

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams. `away_team` is `0` on a bye. |
| `home_score`, `away_score` | `float` | Scores. |
| `home_projected`, `away_projected` | `float` | Projected scores, or `-1`. |
| `home_lineup`, `away_lineup` | `list[`[`BoxPlayer`](#boxplayer)`]` | Players. |
| `winner` | `str` | `HOME`, `AWAY` or `UNDECIDED`. |

## Matchup

Same fields as the [basketball Matchup](../basketball/models.md#matchup).

## Activity

| Attribute | Type | Description |
| --- | --- | --- |
| `date` | `int` | Epoch milliseconds. |
| `actions` | `list[tuple]` | Each action is `(team, action, player_name)`, where `action` is `FA ADDED`, `WAIVER ADDED`, `DROPPED` or `TRADED`. |
