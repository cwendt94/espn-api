"""WNBA League, team, box score and box player branches the other tests don't reach."""

import json
from datetime import datetime, timedelta
from unittest import TestCase, mock

from espn_api.wbasketball.box_player import BoxPlayer
from espn_api.wbasketball.box_score import BoxScore
from espn_api.wbasketball.league import League
from espn_api.wbasketball.team import Team
from tests.wbasketball.unit.test_box_player import _make_box_player_data
from tests.wbasketball.unit.test_box_score import _make_box_score_data
from tests.wbasketball.unit.test_team import _make_team_data


class WnbaLeagueBranchesTest(TestCase):
    def _make_league(self):
        with mock.patch(
            "espn_api.wbasketball.league.BaseLeague.__init__", return_value=None
        ):
            league = League(411647, 2023, fetch_league=False)
        league.year = 2023
        league.current_week = 9
        league.currentMatchupPeriod = 4
        league.matchup_ids = {}
        league.teams = []
        league.espn_request = mock.MagicMock()
        return league

    def test_creating_a_league_fetches_it(self):
        with mock.patch(
            "espn_api.wbasketball.league.BaseLeague.__init__", return_value=None
        ), mock.patch.object(League, "fetch_league") as fetch_league:
            League(411647, 2023)

        fetch_league.assert_called_once_with()

    def test_free_agents_default_to_current_week_and_add_position_id(self):
        league = self._make_league()
        league.espn_request.league_get.return_value = {"players": []}

        self.assertEqual(league.free_agents(position="G", position_id=5), [])

        call = league.espn_request.league_get.call_args
        self.assertEqual(call.kwargs["params"]["scoringPeriodId"], 9)
        filters = json.loads(call.kwargs["headers"]["x-fantasy-filter"])
        self.assertEqual(filters["players"]["filterSlotIds"]["value"], [1, 5])

    def test_box_scores_with_matchup_and_scoring_period(self):
        league = self._make_league()
        league.espn_request.league_get.return_value = {"schedule": []}

        with mock.patch.object(League, "_get_pro_schedule", return_value={}):
            league.box_scores(matchup_period=2, scoring_period=5)

        call = league.espn_request.league_get.call_args
        self.assertEqual(call.kwargs["params"]["scoringPeriodId"], 5)
        self.assertIn('"value": [2]', call.kwargs["headers"]["x-fantasy-filter"])

    def test_box_scores_for_unknown_past_matchup_uses_period_one(self):
        league = self._make_league()
        league.espn_request.league_get.return_value = {"schedule": []}

        with mock.patch.object(League, "_get_pro_schedule", return_value={}):
            league.box_scores(matchup_period=2)

        call = league.espn_request.league_get.call_args
        self.assertEqual(call.kwargs["params"]["scoringPeriodId"], 1)


class WnbaModelsTest(TestCase):
    def test_team_reads_logo_and_schedule_as_away_team(self):
        data = _make_team_data(team_id=2)
        data["logo"] = "https://example.com/liberty.png"
        schedule = [
            {
                "matchupPeriodId": 1,
                "winner": "AWAY",
                "home": {"teamId": 1, "totalPoints": 80.0},
                "away": {"teamId": 2, "totalPoints": 85.0},
            }
        ]

        team = Team(data, {"entries": []}, schedule, 2023)

        self.assertEqual(team.logo_url, "https://example.com/liberty.png")
        self.assertEqual(len(team.schedule), 1)
        self.assertIs(team.schedule[0].away_team, team)

    def test_box_score_builds_both_lineups(self):
        data = _make_box_score_data()
        data["home"]["rosterForMatchupPeriod"]["entries"] = [
            _make_box_player_data(player_id=1)
        ]
        data["away"]["rosterForMatchupPeriod"]["entries"] = [
            _make_box_player_data(player_id=2)
        ]

        box_score = BoxScore(data, {}, True, 2023)

        self.assertEqual([p.playerId for p in box_score.home_lineup], [1])
        self.assertEqual([p.playerId for p in box_score.away_lineup], [2])

    def test_box_player_reads_flat_data_and_upcoming_game(self):
        data = _make_box_player_data(pro_team_id=3)
        data["player"] = data.pop("playerPoolEntry")["player"]
        later = (datetime.now() + timedelta(days=1)).timestamp() * 1000

        player = BoxPlayer(data, {3: (5, later)}, 2023)

        self.assertEqual(player.game_played, 0)
        self.assertEqual(player.pro_opponent, "Ind")
