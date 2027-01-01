"""BaseLeague paths shared by every sport: loading, offers and trade filling."""

from unittest import TestCase, mock

from espn_api.base_league import BaseLeague
from espn_api.base_offer import Offer
from espn_api.requests.espn_requests import EspnFantasyRequests


def _league_data(scoring_period, final_period):
    return {
        "scoringPeriodId": scoring_period,
        "status": {
            "currentMatchupPeriod": 18,
            "firstScoringPeriod": 1,
            "finalScoringPeriod": final_period,
            "previousSeasons": [2021, 2022, 2030],
        },
        "settings": {"name": "Test League"},
        "members": [{"id": "owner-1"}],
    }


class BaseLeagueTest(TestCase):
    def setUp(self):
        self.league = BaseLeague(1, 2023, sport="nfl")
        self.league.espn_request = mock.MagicMock()

    def test_fetch_league_caps_current_week_at_final_scoring_period(self):
        self.league.espn_request.get_league.return_value = _league_data(19, 17)

        settings_class = mock.Mock()

        self.league._fetch_league(SettingsClass=settings_class)

        self.assertEqual(self.league.scoringPeriodId, 19)
        self.assertEqual(self.league.current_week, 17)
        self.assertEqual(self.league.previousSeasons, [2021, 2022])
        settings_class.assert_called_once_with({"name": "Test League"})
        self.assertEqual(self.league.members, [{"id": "owner-1"}])

    def test_fetch_league_before_2018_uses_scoring_period_as_week(self):
        league = BaseLeague(1, 2015, sport="nfl")
        league.espn_request = mock.MagicMock()
        league.espn_request.get_league.return_value = _league_data(19, 17)

        league._fetch_league(SettingsClass=mock.Mock())

        self.assertEqual(league.current_week, 19)

    def test_get_offers_for_one_week(self):
        self.league.espn_request.get_league_offers.return_value = {
            "transactions": [{"id": 1}]
        }

        self.assertEqual(self.league._get_offers(week=4), [{"id": 1}])
        self.league.espn_request.get_league_offers.assert_called_once_with(week=4)

    def test_get_offers_for_whole_season_skips_empty_weeks(self):
        self.league.finalScoringPeriod = 2
        self.league.espn_request.get_league_offers.side_effect = [
            {"transactions": [{"id": 1}]},
            {},
            {"transactions": [{"id": 2}, {"id": 3}]},
        ]

        bids = self.league._get_offers()

        self.assertEqual(bids, [{"id": 1}, {"id": 2}, {"id": 3}])
        self.assertEqual(
            [
                c.kwargs["week"]
                for c in self.league.espn_request.get_league_offers.call_args_list
            ],
            [0, 1, 2],
        )

    def test_roster_entry_player_id_ignores_non_dict_entries(self):
        self.assertIsNone(BaseLeague._roster_entry_player_id(None))
        self.assertIsNone(BaseLeague._roster_entry_player_id(["playerId", 12]))

    def test_trade_fill_returns_early_when_every_trade_has_legs(self):
        trade = mock.Mock(type="TRADE_ACCEPT", items=[mock.Mock(type="TRADE")])
        transactions = [trade]

        result = self.league._fill_trade_accept_from_player_cards(
            transactions, 3, {"TRADE_ACCEPT"}, True, player_class=mock.Mock()
        )

        self.assertIs(result, transactions)
        self.league.espn_request.get_player_card.assert_not_called()

    def test_trade_fill_skips_player_cards_that_are_not_dicts(self):
        trade = mock.Mock(type="TRADE_ACCEPT", items=[], related_transaction_id=None)
        self.league.espn_request.get_player_card.return_value = {
            "players": ["not a card", None]
        }
        player_class = mock.Mock()

        result = self.league._fill_trade_accept_from_player_cards(
            [trade],
            3,
            {"TRADE_ACCEPT"},
            True,
            player_ids=[10],
            player_class=player_class,
        )

        self.assertEqual(result, [trade])
        player_class.assert_not_called()


class OfferEdgeCaseTest(TestCase):
    def test_unknown_status_is_kept_and_repr_has_no_dropped_player(self):
        offer = Offer(
            {
                "status": "FAILED_SOMETHING_NEW",
                "id": 7,
                "bidAmount": 3,
                "teamId": 2,
                "items": [{"type": "ADD", "playerId": 11}],
            },
            {},
            lambda *_: None,
        )

        self.assertEqual(offer.result, "FAILED_SOMETHING_NEW")
        self.assertEqual(
            repr(offer),
            "Offer(Date:None, Player:11, Team:2, Result:FAILED_SOMETHING_NEW, Bid:3)",
        )


class NewsRequestTest(TestCase):
    @mock.patch("requests.get")
    def test_news_get_calls_news_endpoint_and_logs(self, mock_get):
        mock_get.return_value.json.return_value = {"feed": []}
        logger = mock.Mock()
        request = EspnFantasyRequests(
            sport="nfl", year=2023, league_id=1, cookies={"SWID": "s"}, logger=logger
        )

        result = request.news_get(params={"playerId": 5}, extend="/5")

        self.assertEqual(result, {"feed": []})
        mock_get.assert_called_once_with(
            request.NEWS_ENDPOINT + "/5",
            params={"playerId": 5},
            headers=None,
            cookies={"SWID": "s"},
        )
        logger.log_request.assert_called_once()
