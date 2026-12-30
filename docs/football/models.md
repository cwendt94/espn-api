# Football classes

These are the objects a football `League` returns. You don't create them yourself.

## Team

A fantasy team. Found in `league.teams`.

| Attribute | Type | Description |
| --- | --- | --- |
| `team_id` | `int` | Team ID. |
| `team_abbrev` | `str` | Abbreviation. |
| `team_name` | `str` | Team name. |
| `division_id` | `int` | Division ID. |
| `division_name` | `str` | Division name. |
| `owners` | `list[dict]` | Owner records, for example `{'id': '{...}', 'displayName': 'bob123', 'firstName': 'Bob', 'lastName': 'Joe'}`. Names only appear for private leagues. |
| `logo_url` | `str` | Team logo URL. |
| `wins`, `losses`, `ties` | `int` | Season record. |
| `points_for` | `float` | Total points scored. |
| `points_against` | `float` | Total points allowed. |
| `streak_type` | `str` | `WIN` or `LOSS`. |
| `streak_length` | `int` | Length of the current streak. |
| `standing` | `int` | Playoff seed during the season. |
| `final_standing` | `int` | Final place after the playoffs (`0` until known). |
| `playoff_pct` | `float` | ESPN's simulated chance to make the playoffs, 0 to 100. |
| `draft_projected_rank` | `int` | ESPN's projected finish after the draft. |
| `waiver_rank` | `int` | Waiver order position. |
| `acquisitions` | `int` | Players added this season. |
| `acquisition_budget_spent` | `int` | FAAB spent. |
| `drops` | `int` | Players dropped. |
| `trades` | `int` | Trades made. |
| `move_to_ir` | `int` | Moves to injured reserve. |
| `roster` | `list[`[`Player`](#player)`]` | Current roster. |
| `schedule` | `list[Team]` | Opponent for each matchup. On a bye the team is its own opponent. |
| `scores` | `list[float]` | Points scored in each matchup. |
| `outcomes` | `list[str]` | `W`, `L`, `T`, or `U` (undecided) for each matchup. |
| `mov` | `list[float]` | Margin of victory for each matchup. |
| `stats` | `dict` | Season totals for the team, keyed by stat name. |

`schedule`, `scores`, `outcomes` and `mov` share the same index.

| Method | Description |
| --- | --- |
| `get_player_name(playerId: int) -> str` | Name of a player on this roster, or `''`. |

## Player

A player on a roster, or a result from `player_info()`.

| Attribute | Type | Description |
| --- | --- | --- |
| `name` | `str` | Full name. |
| `playerId` | `int` | ESPN player ID. |
| `position` | `str` | Main position, such as `QB` or `TE`. |
| `eligibleSlots` | `list[str]` | Lineup slots the player can fill, such as `['WR/TE', 'TE', 'OP', 'BE', 'IR']`. |
| `lineupSlot` | `str` | Slot the player is in on a fantasy roster. |
| `proTeam` | `str` | NFL team abbreviation, such as `KC`. |
| `jersey` | `str` | Jersey number. |
| `onTeamId` | `int` | Fantasy team ID that rosters the player (`0` for free agents). |
| `acquisitionType` | `str` | How the player was acquired, such as `DRAFT` or `ADD`. |
| `posRank` | `int` | Positional rank. |
| `injuryStatus` | `str` | For example `ACTIVE`, `QUESTIONABLE`, `OUT`. |
| `injured` | `bool` | Whether the player is injured. |
| `active_status` | `str` | `active` if the player recorded stats in their latest game, `inactive` if they didn't, `bye` if there's no game data. |
| `percent_owned` | `float` | Percent of ESPN leagues that roster the player. |
| `percent_started` | `float` | Percent of ESPN leagues that start the player. |
| `total_points` | `float` | Season fantasy points. |
| `avg_points` | `float` | Average points per game. |
| `projected_total_points` | `float` | Projected season points. |
| `projected_avg_points` | `float` | Projected average points. |
| `stats` | `dict` | Stats by week; key `0` is the season. See below. |
| `schedule` | `dict` | NFL schedule by week: `{'1': {'team': 'BAL', 'date': datetime(...)}}`. Filled for rostered players. |
| `transactions` | `list[Transaction]` | Transactions involving the player. Filled for results from `player_info()`. |

Each entry in `stats` can contain:

| Key | Description |
| --- | --- |
| `points`, `projected_points` | Actual and projected fantasy points. |
| `breakdown`, `projected_breakdown` | Raw stat line, such as `{'rushingYards': 87.0, 'rushingTouchdowns': 1.0}`. |
| `points_breakdown`, `projected_points_breakdown` | Fantasy points earned from each stat. |
| `avg_points`, `projected_avg_points` | Averages (meaningful for the season entry). |

## BoxPlayer

A player in a [`BoxScore`](#boxscore) lineup or a result from `free_agents()`. It has every [`Player`](#player) attribute plus:

| Attribute | Type | Description |
| --- | --- | --- |
| `slot_position` | `str` | Lineup slot this week, such as `RB`, `BE` or `IR`. `FA` for free agents. |
| `points` | `float` | Points scored this week. |
| `projected_points` | `float` | Projected points this week. |
| `breakdown`, `projected_breakdown` | `dict` | Raw stat line this week. |
| `points_breakdown`, `projected_points_breakdown` | `dict` | Fantasy points from each stat this week. |
| `pro_opponent` | `str` | NFL opponent this week, or `'None'`. |
| `pro_pos_rank` | `int` | How the opponent ranks against the player's position (lower means tougher). |
| `game_date` | `datetime` | Kickoff time. Not set on a bye week. |
| `game_played` | `int` | `100` once the game has finished, otherwise `0`. |
| `on_bye_week` | `bool` | Whether the player's team is on bye. |

## BoxScore

One matchup from `box_scores()`.

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams in the matchup. `away_team` is `None` on a bye. |
| `home_score`, `away_score` | `float` | Live scores. |
| `home_projected`, `away_projected` | `float` | Projected final scores. |
| `home_lineup`, `away_lineup` | `list[`[`BoxPlayer`](#boxplayer)`]` | Every player on each roster that week, starters and bench. |
| `is_playoff` | `bool` | Whether this is a playoff or consolation matchup. |
| `matchup_type` | `str` | `NONE` for the regular season, or `WINNERS_BRACKET`, `LOSERS_CONSOLATION_LADDER`, `WINNERS_CONSOLATION_LADDER`. |

## Matchup

One matchup from `scoreboard()`, with scores but no lineups.

| Attribute | Type | Description |
| --- | --- | --- |
| `home_team`, `away_team` | [`Team`](#team) | Teams in the matchup. |
| `home_score`, `away_score` | `float` | Final or current scores. |
| `is_playoff` | `bool` | Whether this is a playoff or consolation matchup. |
| `matchup_type` | `str` | Same values as `BoxScore.matchup_type`. |

## Activity

An entry in the league activity feed, from `recent_activity()`.

| Attribute | Type | Description |
| --- | --- | --- |
| `date` | `int` | When it happened, in epoch milliseconds. |
| `actions` | `list[tuple]` | Each action is `(team, action, player, bid_amount)`. |

| Tuple field | Description |
| --- | --- |
| `team` | The [`Team`](#team) involved. |
| `action` | `FA ADDED`, `WAIVER ADDED`, `DROPPED`, `TRADE_SENT`, `TRADE_RECEIVED` or `UNKNOWN`. A trade adds a `TRADE_SENT` row for the team giving the player and a `TRADE_RECEIVED` row for the team receiving the player. |
| `player` | The [`Player`](#player). If ESPN can't find the player, the player ID. |
| `bid_amount` | FAAB bid for `WAIVER ADDED`, otherwise `0`. |

## Transaction

An entry from `transactions()`.

| Attribute | Type | Description |
| --- | --- | --- |
| `id` | `str` | Transaction ID. |
| `team_id` | `int` | Team that made it. |
| `team` | [`Team`](#team) | That team, or `None` if not found. |
| `type` | `str` | For example `WAIVER`, `FREEAGENT` or `TRADE_ACCEPT`. |
| `status` | `str` | For example `EXECUTED`, `CANCELED`, `FAILED_INVALIDPLAYERSOURCE`. |
| `scoring_period` | `int` | Week it belongs to. |
| `date` | `int` | Processed, accepted or proposed time in epoch milliseconds. |
| `bid_amount` | `int` | FAAB bid, if any. |
| `related_transaction_id` | `str` | Linked transaction, for example the proposal behind an accepted trade. |
| `member_id` | `str` | ESPN member who made it. |
| `items` | `list[TransactionItem]` | Players moved. |

### TransactionItem

| Attribute | Type | Description |
| --- | --- | --- |
| `type` | `str` | `ADD`, `DROP`, `TRADE` and so on. |
| `playerId` | `int` | Player ID. |
| `player` | `str` | Player name, or `Unknown`. |
| `from_team_id`, `to_team_id` | `int` | Team the player left and joined. |

## Offer

A waiver or free agent bid from `offers_report()`.

| Attribute | Type | Description |
| --- | --- | --- |
| `id` | `str` | Bid ID. |
| `dateTime` | `datetime` | When the bid processed. |
| `teamId` | `int` | Team that bid. |
| `player` | `int` | ID of the player bid on. |
| `droppedPlayer` | `int` | ID of the player dropped, for processed bids. |
| `amount` | `int` | Bid amount. |
| `result` | `str` | `Processed`, `Outbid`, `Budget Exceeded`, `Position Limit Exceeded`, `Failed Due to Roster Lock`, `Player already dropped` or `Canceled`. |

Use `league.player_map[offer.player]` and `league.get_team_data(offer.teamId)` to turn the IDs into a name and a team.

## Pick

A draft pick, from `league.draft`.

| Attribute | Type | Description |
| --- | --- | --- |
| `team` | [`Team`](#team) | Team that made the pick. |
| `playerId` | `int` | Player ID. |
| `playerName` | `str` | Player name. |
| `round_num` | `int` | Round. |
| `round_pick` | `int` | Pick within the round. |
| `bid_amount` | `int` | Auction price (auction drafts). |
| `keeper_status` | `bool` | Whether the pick was a keeper. |
| `nominatingTeam` | [`Team`](#team) | Team that nominated the player (auction drafts). |

| Method | Description |
| --- | --- |
| `auction_repr() -> str` | Comma-separated team, player ID, name, bid and keeper status. |

## Settings

League settings, from `league.settings`.

| Attribute | Type | Description |
| --- | --- | --- |
| `name` | `str` | League name. |
| `team_count` | `int` | Number of teams. |
| `reg_season_count` | `int` | Regular season matchups. |
| `matchup_periods` | `dict` | Which weeks make up each matchup period. |
| `playoff_team_count` | `int` | Playoff teams. |
| `playoff_matchup_period_length` | `int` | Weeks per playoff matchup. |
| `playoff_seed_tie_rule` | `str` | `TOTAL_POINTS_SCORED`, `H2H_RECORD` or `INTRA_DIVISION_RECORD`. |
| `tie_rule`, `playoff_tie_rule` | `str` | How tied matchups are decided. |
| `scoring_type` | `str` | For example `H2H_POINTS`. |
| `median_scoring` | `bool` | Whether teams also play against the league median each week. |
| `scoring_format` | `list[dict]` | Scoring rules, for example `{'abbr': 'RETD', 'label': 'TD Reception', 'id': 43, 'points': 6.0}`. See the full list in [constant.py](https://github.com/cwendt94/espn-api/blob/master/espn_api/football/constant.py). |
| `position_slot_counts` | `dict[str, int]` | Starting lineup and bench slots, such as `{'QB': 1, 'RB': 2, 'BE': 7}`. |
| `roster_position_limits` | `dict[str, int]` | Most players allowed at each position on a roster. |
| `division_map` | `dict[int, str]` | Division ID to name. |
| `keeper_count` | `int` | Keepers allowed. |
| `veto_votes_required` | `int` | Votes needed to veto a trade. |
| `trade_deadline` | `int` | Trade deadline in epoch milliseconds (`0` if none). |
| `trade_revision_hours` | `int` | Hours in the trade review period. |
| `faab` | `bool` | Whether the league uses a free agent budget. |
| `acquisition_budget` | `int` | FAAB budget. |
| `minimum_bid` | `int` | Smallest allowed bid. |
| `acquisition_limit` | `int` | Season acquisition limit. |
| `matchup_acquisition_limit` | `int` | Acquisition limit per matchup. |
| `matchup_limit_per_scoring_period` | `bool` | Whether the matchup limit applies per scoring period. |
| `waiver_process_days` | `list[str]` | Days waivers run. |
| `waiver_process_hour` | `int` | Hour waivers run. |
