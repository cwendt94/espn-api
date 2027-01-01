"""transactions() must reject any type ESPN doesn't know before calling ESPN."""

from unittest import TestCase, mock

from espn_api.basketball import League as BasketballLeague
from espn_api.football import League as FootballLeague


class TransactionTypeCheckTest(TestCase):
    def _leagues(self):
        for league_class in (FootballLeague, BasketballLeague):
            league = league_class(league_id=123, year=2023, fetch_league=False)
            league.scoringPeriodId = 3
            league.player_map = {}
            league.espn_request = mock.MagicMock()
            league.espn_request.league_get.return_value = {"transactions": []}
            yield league

    def test_unknown_type_is_rejected_without_a_request(self):
        for league in self._leagues():
            with self.subTest(league=type(league).__module__):
                with self.assertRaisesRegex(
                    Exception, r"Invalid transaction type: \['NOT_REAL'\]"
                ):
                    league.transactions(types={"FREEAGENT", "NOT_REAL"})
                league.espn_request.league_get.assert_not_called()

    def test_valid_types_are_requested(self):
        for league in self._leagues():
            with self.subTest(league=type(league).__module__):
                self.assertEqual(league.transactions(types={"WAIVER"}), [])
                league.espn_request.league_get.assert_called_once()
