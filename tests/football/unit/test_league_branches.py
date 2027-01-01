"""Branches of the football League that the main league tests don't reach:
other tiebreaker rules, year checks, filters and error paths."""

import json
from unittest import TestCase, mock

from espn_api.football import League, Player
from espn_api.football.constant import TRANSACTION_TYPES
from espn_api.requests.espn_requests import EspnFantasyRequests


def _load(path):
    with open(path) as data:
        return json.loads(data.read())


class LeagueBranchesTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.league_data = _load("tests/football/unit/data/league_2018_data.json")
        cls.draft_data = _load("tests/football/unit/data/league_draft_2018.json")
        cls.players_data = _load("tests/football/unit/data/league_players_2018.json")
        cls.pro_schedule_data = _load("tests/football/unit/data/pro_schedule_2024.json")

    def load_league(self):
        """Builds the 2018 league from stored data, with no request to ESPN."""
        with mock.patch.object(
            EspnFantasyRequests, "get_league", return_value=self.league_data
        ), mock.patch.object(
            EspnFantasyRequests, "get_league_draft", return_value=self.draft_data
        ), mock.patch.object(
            EspnFantasyRequests, "get_pro_players", return_value=self.players_data
        ), mock.patch.object(
            EspnFantasyRequests,
            "get_pro_schedule",
            return_value=self.pro_schedule_data,
        ):
            return League(123, 2018)

    # standings_weekly

    def test_standings_weekly_before_first_matchup_uses_standings(self):
        league = self.load_league()
        league.currentMatchupPeriod = 1

        self.assertEqual(league.standings_weekly(1), league.standings())

    @mock.patch("espn_api.football.helper.random.random", return_value=0.5)
    def test_standings_weekly_h2h_record_rule(self, _):
        league = self.load_league()
        by_points = [team.team_id for team in league.standings_weekly(7)]
        league.settings.playoff_seed_tie_rule = "H2H_RECORD"

        standings = [team.team_id for team in league.standings_weekly(7)]

        # Teams 2, 8 and 9 tie on record; head to head puts 9 behind them.
        self.assertEqual(by_points, [4, 11, 9, 2, 8, 5, 7, 3, 1, 10])
        self.assertEqual(standings, [4, 11, 2, 8, 9, 5, 7, 3, 1, 10])

    @mock.patch("espn_api.football.helper.random.random", return_value=0.5)
    def test_standings_weekly_intra_division_record_rule(self, _):
        league = self.load_league()
        league.settings.playoff_seed_tie_rule = "INTRA_DIVISION_RECORD"

        standings = [team.team_id for team in league.standings_weekly(7)]

        # The league has one division, so this matches the head to head order.
        self.assertEqual(standings, [4, 11, 2, 8, 9, 5, 7, 3, 1, 10])

    def test_standings_weekly_unknown_rule_raises(self):
        league = self.load_league()
        league.settings.playoff_seed_tie_rule = "NOT_A_RULE"

        with self.assertRaises(ValueError):
            league.standings_weekly(4)

    # Year checks and filters

    def test_recent_activity_and_free_agents_need_2019_or_later(self):
        league = self.load_league()

        with self.assertRaisesRegex(Exception, "recent activity"):
            league.recent_activity()
        with self.assertRaisesRegex(Exception, "free agents"):
            league.free_agents()

    def test_recent_activity_filters_by_message_type(self):
        league = League(league_id=123, year=2019, fetch_league=False)
        league.espn_request = mock.MagicMock()
        league.espn_request.league_get.return_value = {"topics": []}

        self.assertEqual(league.recent_activity(msg_type="FA"), [])

        headers = league.espn_request.league_get.call_args.kwargs["headers"]
        filters = json.loads(headers["x-fantasy-filter"])
        self.assertEqual(
            filters["topics"]["filterIncludeMessageTypeIds"]["value"], [178]
        )

    def test_free_agents_adds_position_id_to_slot_filter(self):
        league = League(league_id=123, year=2019, fetch_league=False)
        league.current_week = 3
        league.espn_request = mock.MagicMock()
        league.espn_request.league_get.return_value = {"players": []}

        with mock.patch.object(
            League, "_get_pro_schedule", return_value={}
        ), mock.patch.object(League, "_get_positional_ratings", return_value={}):
            self.assertEqual(league.free_agents(position="QB", position_id=16), [])

        headers = league.espn_request.league_get.call_args.kwargs["headers"]
        filters = json.loads(headers["x-fantasy-filter"])
        self.assertEqual(filters["players"]["filterSlotIds"]["value"], [0, 16])

    # player_info, transactions and offers

    def test_player_info_returns_a_list_for_several_player_cards(self):
        league = self.load_league()
        card = _load("tests/football/unit/data/league_2019_playerCard.json")
        player = card["players"][0]
        league.espn_request = mock.MagicMock()
        league.espn_request.get_player_card.return_value = {"players": [player, player]}
        league.espn_request.get_pro_schedule.return_value = self.pro_schedule_data

        players = league.player_info(playerId=[player["id"], player["id"]])

        self.assertIsInstance(players, list)
        self.assertEqual(len(players), 2)
        self.assertTrue(all(isinstance(p, Player) for p in players))

    def test_transactions_rejects_more_types_than_espn_has(self):
        league = League(league_id=123, year=2019, fetch_league=False)
        league.scoringPeriodId = 3
        league.espn_request = mock.MagicMock()

        with self.assertRaisesRegex(Exception, "Invalid transaction type"):
            league.transactions(types=TRANSACTION_TYPES | {"NOT_REAL"})
        league.espn_request.league_get.assert_not_called()

    def test_offers_report_with_no_bids_is_empty(self):
        league = League(league_id=123, year=2019, fetch_league=False)
        league.espn_request = mock.MagicMock()
        league.espn_request.get_league_offers.return_value = {"transactions": []}

        self.assertEqual(league.offers_report(week=2), [])
        league.espn_request.get_league_offers.assert_called_once_with(week=2)
