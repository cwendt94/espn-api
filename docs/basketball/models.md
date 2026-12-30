# Basketball classes

## Team

| Attribute | Type | Description |
| --- | --- | --- |
| `team_id` | `int` | Team ID. |
| `team_abbrev`, `team_name` | `str` | Abbreviation and name. |
| `division_id`, `division_name` | `int`, `str` | Division. |
| `owners` | `list[dict]` | Owner records (names only for private leagues). |
| `logo_url` | `str` | Team logo URL. |
| `wins`, `losses`, `ties` | `int` | Season record. In category leagues each category counts. |
| `points_for`, `points_against` | `float` | Total points scored and allowed. |
| `standing` | `int` | Playoff seed. |
| `final_standing` | `int` | Final place after the playoffs. |
| `acquisitions`, `drops`, `trades` | `int` | Transaction counts. |
| `acquisition_budget_spent` | `int` | FAAB spent. |
| `stats` | `dict` | Season stat totals by category, or `None`. |
| `roster` | `list[`[`Player`](#player)`]` | Current roster. |
| `schedule` | `list[`[`Matchup`](#matchup)`]` | Every matchup this team plays. |

## Player

| Attribute | Type | Description |
| --- | --- | --- |
| `name` | `str` | Full name. |
| `playerId` | `int` | ESPN player ID. |
| `position` | `str` | Main position, such as `PG`. |
| `eligibleSlots` | `list[str]` | Lineup slots the player can fill. |
| `lineupSlot` | `str` | Current slot on a fantasy roster. |
| `proTeam` | `str` | NBA team abbreviation. |
| `acquisitionType` | `str` | How the player was acquired. |
| `posRank` | `int` | Positional rank. |
| `injuryStatus` | `str` | For example `ACTIVE`, `DAY_TO_DAY`, `OUT`. |
| `injured` | `bool` | Whether the player is injured. |
| `expected_return_date` | `date` | ESPN's expected return date, or `None`. |
| `total_points`, `avg_points` | `float` | Season fantasy points and average. |
| `projected_total_points`, `projected_avg_points` | `float` | Projected season points and average. |
| `stats` | `dict` | Stats by split; see the [guide](index.md#players). |
| `schedule` | `dict` | NBA schedule by scoring period: `{'2': {'team': 'BKN', 'date': datetime(...)}}`. |
| `news` | `list[dict]` | Recent news (`published`, `headline`, `story`), filled by `player_info(include_news=True)`. |
| `transactions` | `list[Transaction]` | Transactions involving the player, filled for `player_info()` results. |
| `year` | `int` | Season the stats belong to. |

| Property | Description |
| --- | --- |
| `nine_cat_averages` | Season averages for the nine standard categories: `PTS`, `REB`, `AST`, `STL`, `BLK`, `3PM`, `FG%`, `FT%`, `TO`. |

## BoxPlayer

A player in a box score lineup. Has every [`Player`](#player) attribute plus:

| Attribute | Type | Description |
| --- | --- | --- |
| `slot_position` | `str` | Lineup slot, such as `PG` or `BE`. |
| `points` | `float` | Fantasy points for the matchup (or the day, with `matchup_total=False`). |
| `points_breakdown` | `dict` | Points or stats by category, such as `{'PTS': 22.0, 'AST': 18.0}`. |
| `pro_opponent` | `str` | NBA opponent for the scoring period, or `'None'`. |
| `game_played` | `int` | `100` once the game has finished, otherwise `0`. |

## H2HPointsBoxScore

Box score for head-to-head points leagues.

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams. `away_team` is `0` on a bye. |
| `home_score`, `away_score` | `float` | Scores. |
| `home_projected`, `away_projected` | `float` | Projected scores, or `-1` when it isn't the current matchup. |
| `home_lineup`, `away_lineup` | `list[`[`BoxPlayer`](#boxplayer)`]` | Players. |
| `winner` | `str` | `HOME`, `AWAY` or `UNDECIDED`. |
| `scoring_period` | `int` | Scoring period loaded. |

## H2HCategoryBoxScore

Box score for head-to-head category and most-categories leagues.

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams. |
| `home_wins`, `home_losses`, `home_ties` | `int` | Categories won, lost and tied by the home team. |
| `away_wins`, `away_losses`, `away_ties` | `int` | The same for the away team. |
| `home_stats`, `away_stats` | `dict` | Per category: `{'PTS': {'value': 512.0, 'result': 'WIN'}, ...}`. |
| `home_lineup`, `away_lineup` | `list[`[`BoxPlayer`](#boxplayer)`]` | Players. |
| `winner` | `str` | `HOME`, `AWAY` or `UNDECIDED`. |
| `scoring_period` | `int` | Scoring period loaded. |

## Matchup

From `scoreboard()` and `team.schedule`.

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams. |
| `home_final_score`, `away_final_score` | `float` | Final scores. |
| `home_team_live_score`, `away_team_live_score` | `float` | Category leagues: wins plus half of ties so far, or `None`. |
| `home_team_cats`, `away_team_cats` | `dict` | Category leagues: `{'PTS': {'score': 520.0, 'result': 'WIN'}, ...}`, or `None`. |
| `winner` | `str` | `HOME`, `AWAY`, `TIE` or `UNDECIDED`. |

## Activity

| Attribute | Type | Description |
| --- | --- | --- |
| `date` | `int` | Epoch milliseconds. |
| `actions` | `list[tuple]` | Each action is `(team, action, player_name, position)`. |

`action` is `FA ADDED`, `WAIVER ADDED`, `DROPPED`, `TRADED`, or `MOVED` when `include_moved=True`. `position` is the new lineup slot for `MOVED` actions and `''` otherwise.

## Transaction

Same fields as the [football Transaction](../football/models.md#transaction) and [TransactionItem](../football/models.md#transactionitem).

## Pick

Same fields as the [football Pick](../football/models.md#pick).

## Settings

Basketball leagues use the shared settings fields listed under [football Settings](../football/models.md#settings), except the football-only `scoring_format`, `position_slot_counts` and `roster_position_limits`. `scoring_type` is `H2H_POINTS`, `H2H_CATEGORY` or `H2H_MOST_CATEGORIES`.
