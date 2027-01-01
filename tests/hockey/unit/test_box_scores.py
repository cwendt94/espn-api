from unittest import TestCase, mock

from espn_api.hockey import League


class BoxScoresTest(TestCase):
    def _make_league(self):
        with mock.patch(
            "espn_api.hockey.league.BaseLeague.__init__", return_value=None
        ):
            league = League(123, 2024, fetch_league=False)
        league.year = 2024
        league.currentMatchupPeriod = 5
        league.current_week = 8
        league.matchup_ids = {3: ["5", "6"], 4: ["7"]}
        league.teams = []
        league.espn_request = mock.Mock()
        league.espn_request.league_get.return_value = {"schedule": []}
        return league

    def test_scoring_period_finds_its_matchup_period(self):
        league = self._make_league()

        with mock.patch.object(league, "_get_pro_schedule", return_value={}):
            result = league.box_scores(scoring_period=6)

        self.assertEqual(result, [])
        call = league.espn_request.league_get.call_args
        self.assertEqual(call.kwargs["params"]["scoringPeriodId"], 6)
        self.assertIn('"value": [3]', call.kwargs["headers"]["x-fantasy-filter"])

    def test_past_matchup_period_uses_its_last_scoring_period(self):
        league = self._make_league()

        with mock.patch.object(league, "_get_pro_schedule", return_value={}):
            league.box_scores(matchup_period=3)

        call = league.espn_request.league_get.call_args
        self.assertEqual(call.kwargs["params"]["scoringPeriodId"], "6")
        self.assertIn('"value": [3]', call.kwargs["headers"]["x-fantasy-filter"])
