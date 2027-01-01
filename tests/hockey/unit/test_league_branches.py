"""Hockey League branches, box scores and box players, built from stored data
with every ESPN request mocked."""

import copy
import json
from datetime import datetime, timedelta
from unittest import TestCase, mock

from espn_api.hockey import League
from espn_api.hockey.activity import Activity
from espn_api.hockey.box_player import BoxPlayer
from espn_api.hockey.box_score import BoxScore
from espn_api.hockey.matchup import Matchup
from espn_api.requests.espn_requests import EspnFantasyRequests


def _load(path):
    with open(path) as data:
        return json.loads(data.read())


def _millis(moment):
    return moment.timestamp() * 1000


class HockeyLeagueBranchesTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.league_data = _load("tests/hockey/unit/data/league_data.json")
        cls.player_data = _load("tests/hockey/unit/data/player_data.json")

    def setUp(self):
        patches = [
            mock.patch.object(
                EspnFantasyRequests, "get_league", return_value=self.league_data
            ),
            mock.patch.object(EspnFantasyRequests, "get_league_draft", return_value={}),
            mock.patch.object(
                EspnFantasyRequests, "get_pro_players", return_value=self.player_data
            ),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)
        self.league = League(1, 2020)

    def test_standings_sort_by_final_rank(self):
        standings = [team.team_id for team in self.league.standings()]

        self.assertEqual(standings, [2, 10, 1, 5, 3, 9, 4, 8, 6, 7])

    def test_methods_that_need_2019_or_later(self):
        self.league.year = 2018

        with self.assertRaisesRegex(Exception, "recent activity"):
            self.league.recent_activity()
        with self.assertRaisesRegex(Exception, "free agents"):
            self.league.free_agents()
        with self.assertRaisesRegex(Exception, "box score"):
            self.league.box_scores()

    def test_recent_activity_filters_by_message_type(self):
        with mock.patch.object(
            EspnFantasyRequests, "league_get", return_value={"topics": []}
        ) as league_get:
            self.assertEqual(self.league.recent_activity(msg_type="TRADED"), [])

        filters = json.loads(league_get.call_args.kwargs["headers"]["x-fantasy-filter"])
        self.assertEqual(
            filters["topics"]["filterIncludeMessageTypeIds"]["value"], [244]
        )

    def test_free_agents_builds_slot_filter_from_position_and_id(self):
        with mock.patch.object(
            EspnFantasyRequests, "league_get", return_value={"players": []}
        ) as league_get, mock.patch.object(
            League, "_get_pro_schedule", return_value={}
        ):
            self.assertEqual(
                self.league.free_agents(position="Goalie", position_id=6), []
            )

        filters = json.loads(league_get.call_args.kwargs["headers"]["x-fantasy-filter"])
        self.assertEqual(filters["players"]["filterSlotIds"]["value"], [5, 6])

    def test_box_scores_with_matchup_and_scoring_period(self):
        with mock.patch.object(
            EspnFantasyRequests, "league_get", return_value={"schedule": []}
        ) as league_get, mock.patch.object(
            League, "_get_pro_schedule", return_value={}
        ):
            self.league.box_scores(matchup_period=2, scoring_period=12)

        call = league_get.call_args
        self.assertEqual(call.kwargs["params"]["scoringPeriodId"], 12)
        self.assertIn('"value": [2]', call.kwargs["headers"]["x-fantasy-filter"])

    def test_box_scores_for_unknown_past_matchup_uses_period_one(self):
        self.league.matchup_ids = {}
        with mock.patch.object(
            EspnFantasyRequests, "league_get", return_value={"schedule": []}
        ) as league_get, mock.patch.object(
            League, "_get_pro_schedule", return_value={}
        ):
            self.league.box_scores(matchup_period=2)

        self.assertEqual(league_get.call_args.kwargs["params"]["scoringPeriodId"], 1)


class HockeyBoxScoreTest(TestCase):
    @classmethod
    def setUpClass(cls):
        box_data = _load("tests/hockey/unit/data/box_score_data.json")
        cls.matchup = box_data["schedule"][0]
        cls.entry = cls.matchup["home"]["rosterForMatchupPeriod"]["entries"][0]

    def test_box_player_reads_opponent_and_game_state(self):
        pro_team = self.entry["playerPoolEntry"]["player"]["proTeamId"]
        long_ago = _millis(datetime.now() - timedelta(days=2))
        later = _millis(datetime.now() + timedelta(days=2))

        finished = BoxPlayer(self.entry, {pro_team: (1, long_ago)})
        upcoming = BoxPlayer(self.entry, {pro_team: (1, later)})

        self.assertEqual(finished.pro_opponent, "Boston Bruins")
        self.assertEqual(finished.game_played, 100)
        self.assertEqual(upcoming.game_played, 0)
        self.assertEqual(
            repr(finished), f"Player(Esa  Lindell, points:{finished.points})"
        )

    def test_box_player_reads_flat_player_data(self):
        entry = {
            "lineupSlotId": 4,
            "player": self.entry["playerPoolEntry"]["player"],
        }

        player = BoxPlayer(entry, {})

        self.assertEqual(player.name, "Esa  Lindell")
        self.assertEqual(player.slot_position, "Defense")
        self.assertEqual(player.pro_opponent, "None")

    def test_box_score_prefers_live_points(self):
        data = copy.deepcopy(self.matchup)
        data["home"]["totalPointsLive"] = 41.256
        data["home"]["totalProjectedPointsLive"] = 50.011
        data["away"]["totalPointsLive"] = 38.5

        box_score = BoxScore(data, {}, by_matchup=True)

        self.assertEqual(box_score.home_score, 41.26)
        self.assertEqual(box_score.home_projected, 50.01)
        self.assertEqual(box_score.away_score, 38.5)
        self.assertEqual(box_score.away_projected, -1)


class HockeyModelsTest(TestCase):
    def test_matchup_repr_without_live_scores(self):
        matchup = Matchup(
            {
                "home": {"teamId": 1, "totalPoints": 3},
                "away": {"teamId": 2, "totalPoints": 2},
                "winner": "HOME",
            }
        )

        self.assertEqual(repr(matchup), "Matchup(1, 2)")

    def test_trade_activity_uses_sending_team(self):
        teams = {1: "Team(A)", 2: "Team(B)"}
        data = {
            "date": 1,
            "messages": [{"messageTypeId": 244, "from": 1, "to": 2, "targetId": 9}],
        }

        activity = Activity(data, {9: "Some Skater"}, teams.get)

        self.assertEqual(activity.actions, [("Team(A)", "TRADED", "Some Skater")])
