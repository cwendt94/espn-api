"""Builds a whole basketball League from ESPN-shaped data, with every request
mocked, plus League and box score branches the other tests don't reach."""

import json
from datetime import datetime, timedelta
from unittest import TestCase, mock

from espn_api.basketball import League
from espn_api.basketball.box_player import BoxPlayer
from espn_api.basketball.box_score import H2HCategoryBoxScore, H2HPointsBoxScore
from espn_api.basketball.constant import TRANSACTION_TYPES
from espn_api.basketball.player import Player
from espn_api.requests.espn_requests import EspnFantasyRequests
from tests.basketball.unit.test_box_score import _make_box_player_data
from tests.basketball.unit.test_player import _make_player_data
from tests.basketball.unit.test_team import _make_team_data


def _settings():
    return {
        "name": "Hoops League",
        "size": 2,
        "scoringSettings": {
            "scoringType": "H2H_POINTS",
            "matchupTieRule": "NONE",
            "playoffMatchupTieRule": "NONE",
        },
        "scheduleSettings": {
            "matchupPeriodCount": 20,
            "matchupPeriods": {"1": [1, 2]},
            "playoffTeamCount": 2,
            "playoffSeedingRule": "TOTAL_POINTS_SCORED",
            "divisions": [{"id": 1, "name": "West"}],
        },
        "tradeSettings": {"vetoVotesRequired": 1},
        "draftSettings": {"keeperCount": 0},
        "acquisitionSettings": {"isUsingAcquisitionBudget": False},
    }


def _matchup(period, home_id, away_id=None):
    matchup = {
        "matchupPeriodId": period,
        "winner": "HOME",
        "home": {
            "teamId": home_id,
            "totalPoints": 100.0,
            "pointsByScoringPeriod": {str(period * 2 - 1): 50.0, str(period * 2): 50.0},
        },
    }
    if away_id is not None:
        matchup["away"] = {"teamId": away_id, "totalPoints": 90.0}
    return matchup


def _league_data():
    home = _make_team_data(team_id=1, name="Lakers")
    home["roster"] = {"entries": [_make_player_data()]}
    away = _make_team_data(team_id=2, name="Celtics")
    away["roster"] = {"entries": []}
    return {
        "seasonId": 2023,
        "scoringPeriodId": 4,
        "status": {
            "currentMatchupPeriod": 2,
            "firstScoringPeriod": 1,
            "finalScoringPeriod": 150,
            "previousSeasons": [],
        },
        "settings": _settings(),
        "members": [],
        "teams": [home, away],
        # Week 3 is a bye for team 1 (no away side).
        "schedule": [_matchup(1, 1, 2), _matchup(2, 2, 1), _matchup(3, 1)],
    }


class BasketballLeagueLoadTest(TestCase):
    def setUp(self):
        patches = [
            mock.patch.object(
                EspnFantasyRequests, "get_league", return_value=_league_data()
            ),
            mock.patch.object(EspnFantasyRequests, "get_league_draft", return_value={}),
            mock.patch.object(
                EspnFantasyRequests,
                "get_pro_players",
                return_value=[{"id": 1234, "fullName": "Test Player"}],
            ),
            mock.patch.object(
                EspnFantasyRequests, "get_pro_schedule", return_value={"settings": {}}
            ),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)
        self.league = League(411647, 2023)

    def test_teams_are_built_and_linked_into_each_schedule(self):
        lakers, celtics = self.league.teams

        self.assertEqual(lakers.division_name, "West")
        self.assertEqual([p.name for p in lakers.roster], ["Test Player"])
        self.assertEqual(len(lakers.schedule), 2)
        self.assertEqual(len(celtics.schedule), 2)
        first = lakers.schedule[0]
        self.assertIs(first.home_team, lakers)
        self.assertIs(first.away_team, celtics)
        second = celtics.schedule[1]
        self.assertIs(second.home_team, celtics)
        self.assertIs(second.away_team, lakers)

    def test_league_state_and_box_score_class(self):
        self.assertEqual(self.league.current_week, 4)
        self.assertEqual(self.league.matchup_ids[1], ["1", "2"])
        self.assertIs(self.league.BoxScoreClass, H2HPointsBoxScore)

    def test_transactions_rejects_more_types_than_espn_has(self):
        with mock.patch.object(EspnFantasyRequests, "league_get") as league_get:
            with self.assertRaisesRegex(Exception, "Invalid transaction type"):
                self.league.transactions(types=TRANSACTION_TYPES | {"NOT_REAL"})
        league_get.assert_not_called()

    def test_free_agents_adds_position_id_to_slot_filter(self):
        with mock.patch.object(
            EspnFantasyRequests, "league_get", return_value={"players": []}
        ) as league_get:
            self.assertEqual(self.league.free_agents(position="PG", position_id=11), [])

        filters = json.loads(league_get.call_args.kwargs["headers"]["x-fantasy-filter"])
        self.assertEqual(filters["players"]["filterSlotIds"]["value"], [0, 11])

    def test_box_scores_with_matchup_and_scoring_period(self):
        with mock.patch.object(
            EspnFantasyRequests, "league_get", return_value={"schedule": []}
        ) as league_get:
            self.league.box_scores(matchup_period=1, scoring_period=2)

        call = league_get.call_args
        self.assertEqual(call.kwargs["params"]["scoringPeriodId"], 2)
        self.assertIn('"value": [1]', call.kwargs["headers"]["x-fantasy-filter"])

    def test_box_scores_for_unknown_past_matchup_uses_period_one(self):
        self.league.matchup_ids = {}
        with mock.patch.object(
            EspnFantasyRequests, "league_get", return_value={"schedule": []}
        ) as league_get:
            self.league.box_scores(matchup_period=1)

        self.assertEqual(league_get.call_args.kwargs["params"]["scoringPeriodId"], 1)

    def test_player_info_for_one_player_can_include_news(self):
        card = _make_player_data(full_name="Test Player", player_id=1234)
        with mock.patch.object(
            EspnFantasyRequests, "get_player_card", return_value={"players": [card]}
        ), mock.patch.object(
            EspnFantasyRequests, "get_player_news", return_value={"feed": []}
        ) as get_news:
            player = self.league.player_info(name="Test Player", include_news=True)

        self.assertIsInstance(player, Player)
        self.assertEqual(player.name, "Test Player")
        get_news.assert_called_once_with(1234)


class BasketballBoxScoreBranchesTest(TestCase):
    def test_points_box_score_prefers_live_points_and_handles_a_bye(self):
        data = {
            "winner": "UNDECIDED",
            "home": {
                "teamId": 1,
                "totalPointsLive": 88.456,
                "totalProjectedPointsLive": 101.123,
                "rosterForMatchupPeriod": {"entries": []},
            },
        }

        box_score = H2HPointsBoxScore(data, {}, True, 2023)

        self.assertEqual(
            (box_score.home_score, box_score.home_projected), (88.46, 101.12)
        )
        self.assertEqual(
            (box_score.away_score, box_score.away_projected, box_score.away_lineup),
            (0, -1, []),
        )
        self.assertEqual(repr(box_score), "Box Score(BYE at 1)")

    def test_category_box_score_handles_a_bye(self):
        data = {"winner": "UNDECIDED", "home": {"teamId": 1, "cumulativeScore": {}}}

        box_score = H2HCategoryBoxScore(data, {}, True, 2023)

        self.assertEqual(
            (box_score.away_wins, box_score.away_stats, box_score.away_lineup),
            (0, {}, []),
        )

    def test_box_player_reads_flat_data_and_upcoming_home_game(self):
        data = _make_box_player_data(pro_team_id=1)
        data["player"] = data.pop("playerPoolEntry")["player"]
        later = (datetime.now() + timedelta(days=1)).timestamp() * 1000
        pro_schedule = {
            1: {"1": [{"awayProTeamId": 1, "homeProTeamId": 2, "date": later}]}
        }

        player = BoxPlayer(data, pro_schedule, 2023, 1)

        self.assertEqual(player.game_played, 0)
        self.assertEqual(player.pro_opponent, "BOS")

    def test_nine_cat_averages_keep_only_nine_cat_stats(self):
        stats = [
            {
                "id": "002023",
                "seasonId": 2023,
                "scoringPeriodId": 0,
                "stats": {"0": 500, "19": 0.4876},
                "averageStats": {"0": 25.33, "19": 0.48765, "42": 10},
            }
        ]
        player = Player(_make_player_data(stats=stats), 2023)

        self.assertEqual(player.nine_cat_averages, {"PTS": 25.3, "FG%": 0.488})
