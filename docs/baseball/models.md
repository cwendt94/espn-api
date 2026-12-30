# Baseball classes

## Team

| Attribute | Type | Description |
| --- | --- | --- |
| `team_id` | `int` | Team ID. |
| `team_abbrev`, `team_name` | `str` | Abbreviation and name. |
| `division_id`, `division_name` | `int`, `str` | Division. |
| `owners` | `list[dict]` | Owner records. |
| `logo_url` | `str` | Team logo URL. |
| `wins`, `losses`, `ties` | `int` | Overall record. |
| `home_wins`, `home_losses`, `home_ties` | `int` | Record as the home team. |
| `away_wins`, `away_losses`, `away_ties` | `int` | Record as the away team. |
| `division_wins`, `division_losses`, `division_ties` | `int` | Record against the division. |
| `points_for`, `points_against` | `float` | Points scored and allowed. |
| `points` | `float` | Roto points in rotisserie leagues. |
| `streak_type`, `streak_length` | `str`, `int` | Current streak. |
| `standing`, `final_standing` | `int` | Playoff seed and final place. |
| `current_projected_rank` | `int` | ESPN's projected finish. |
| `waiver_rank` | `int` | Waiver order position. |
| `roster` | `list[`[`Player`](#player)`]` | Current roster. |
| `schedule` | `list[`[`Matchup`](#matchup)`]` | Matchups. |

## Player

| Attribute | Type | Description |
| --- | --- | --- |
| `name`, `first_name`, `last_name` | `str` | Names. |
| `playerId` | `int` | ESPN player ID. |
| `position` | `str` | Default position, such as `SP` or `OF`. |
| `eligibleSlots` | `list[str]` | Lineup slots the player can fill. |
| `lineupSlot` | `str` | Current slot on a fantasy roster. |
| `proTeam` | `str` | MLB team abbreviation. |
| `jersey` | `str` | Jersey number. |
| `laterality` | `str` | Throwing hand. |
| `stance` | `str` | Batting stance. |
| `status` | `str` | Roster status, such as `ONTEAM`, `FREEAGENT` or `WAIVERS`. |
| `on_team_id` | `int` | Fantasy team that rosters the player. |
| `acquisitionType` | `str` | How the player was acquired. |
| `acquisitionDate` | `datetime` | When the player was acquired, or `None`. |
| `injuryStatus`, `injured` | `str`, `bool` | Injury status. |
| `active` | `bool` | Whether the player is active in MLB. |
| `droppable` | `bool` | Whether the player can be dropped. |
| `lineup_locked`, `roster_locked`, `trade_locked` | `bool` | Lock flags. |
| `keeper_value`, `keeper_value_future` | `int` | Keeper values. |
| `percent_owned`, `percent_started` | `float` | Ownership across ESPN leagues. |
| `percent_owned_change` | `float` | Change in ownership. |
| `adp`, `adp_change` | `float` | Average draft position and its change. |
| `auction_value`, `auction_value_change` | `float` | Average auction value and its change. |
| `draft_ranks` | `dict` | Draft ranks by type, such as `{'STANDARD': {'rank': 12, 'auction_value': 34}}`. |
| `season_outlook` | `str` | ESPN's season outlook text. |
| `last_news_date` | `datetime` | Date of the latest news item. |
| `total_points`, `projected_total_points` | `float` | Season fantasy points and projection. |
| `stats` | `dict` | Season (`0`) and daily box score stats by scoring period. |
| `stats_splits` | `dict` | Stats grouped by split: `season`, `last_7`, `last_15`, `last_30`, `box_score`. |
| `transactions` | `list[Transaction]` | Filled for `player_info()` results. |

## BoxPlayer

A player in a points box score lineup. Has every [`Player`](#player) attribute plus `slot_position`, `points`, `points_breakdown`, `projected_points`, `projected_breakdown`, `pro_opponent`, `pro_pos_rank`, `game_date`, `game_played` and `on_bye_week`, as described for the [football BoxPlayer](../football/models.md#boxplayer).

## H2HPointsBoxScore

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams. |
| `home_score`, `away_score` | `float` | Scores. |
| `home_projected`, `away_projected` | `float` | Projected scores, or `-1`. |
| `home_lineup`, `away_lineup` | `list[`[`BoxPlayer`](#boxplayer)`]` | Players. |
| `winner` | `str` | `HOME`, `AWAY` or `UNDECIDED`. |

## H2HCategoryBoxScore

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams. |
| `home_wins`, `home_losses`, `home_ties` | `int` | Categories won, lost and tied by the home team. |
| `away_wins`, `away_losses`, `away_ties` | `int` | The same for the away team. |
| `home_stats`, `away_stats` | `dict` | Per category: `{'HR': {'value': 12.0, 'result': 'WIN'}, ...}`. |
| `winner` | `str` | `HOME`, `AWAY` or `UNDECIDED`. |

## RotoBoxScore

Rotisserie leagues have no head-to-head games. One `RotoBoxScore` covers a matchup period for the whole league.

| Attribute | Type | Description |
| --- | --- | --- |
| `matchup_period` | `int` | Matchup period covered. |
| `teams` | `list[dict]` | One entry per team (see below). |
| `winner`, `home_team`, `away_team` | `None` | Always `None` in roto. |

Each entry in `teams`:

| Key | Description |
| --- | --- |
| `team` | The [`Team`](#team). |
| `total_points` | Roto points (sum of category ranks). |
| `stats` | Per category: `{'ERA': {'score': 3.12, 'rank': 9.0}, ...}`. A rate stat with a zero denominator is `float('inf')`. |
| `lineup` | `list[BoxPlayer]` for the scoring period. |

## Matchup

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams. |
| `home_final_score`, `away_final_score` | `float` | Final scores. |
| `home_team_live_score`, `away_team_live_score` | `float` | Category leagues: wins plus half of ties, or `None`. |
| `winner` | `str` | `HOME`, `AWAY`, `TIE` or `UNDECIDED`. |

## Activity

| Attribute | Type | Description |
| --- | --- | --- |
| `date` | `int` | Epoch milliseconds. |
| `actions` | `list[tuple]` | Each action is `(team, action, player_name)`, where `action` is `FA ADDED`, `WAIVER ADDED`, `DROPPED` or `TRADED`. |

## Transaction

| Attribute | Type | Description |
| --- | --- | --- |
| `id` | `str` | Transaction ID. |
| `team_id`, `team` | `int`, [`Team`](#team) | Team that made it. |
| `type` | `str` | For example `WAIVER`, `FREEAGENT`, `TRADE_ACCEPT`, `DRAFT`. |
| `status` | `str` | For example `EXECUTED` or `PENDING`. |
| `is_pending` | `bool` | Whether it hasn't processed yet. |
| `scoring_period` | `int` | Scoring period it belongs to. |
| `date` | `datetime` | Processed or proposed time, or `None`. |
| `bid_amount` | `int` | FAAB bid, if any. |
| `execution_type` | `str` | How ESPN executed it. |
| `rating` | `int` | ESPN's trade rating, if any. |
| `comment` | `str` | Comment attached to a trade proposal. |
| `related_transaction_id` | `str` | Linked transaction. |
| `member_id` | `str` | ESPN member who made it. |
| `items` | `list[TransactionItem]` | Players moved. |

### TransactionItem

| Attribute | Type | Description |
| --- | --- | --- |
| `type` | `str` | `ADD`, `DROP`, `LINEUP`, `TRADE` and so on. |
| `player_name` | `str` | Player name, or `Unknown`. |
| `from_team_id`, `to_team_id` | `int` | Team the player left and joined. |
| `from_lineup_slot_id`, `to_lineup_slot_id` | `int` | Lineup slots, for lineup moves. |
| `is_keeper` | `bool` | Whether a draft pick was a keeper. |
| `overall_pick_number` | `int` | Overall pick number, for draft transactions. |

Note that baseball's `TransactionItem` uses `player_name`, while football and basketball use `player` and also include `playerId`.

## Settings

The shared settings fields listed under [football Settings](../football/models.md#settings), plus `position_slot_counts` (starting and bench slots by position). `scoring_type` is `H2H_POINTS`, `H2H_CATEGORY` or `ROTO`.
