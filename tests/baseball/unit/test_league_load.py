"""Builds a whole baseball League from ESPN-shaped data, with every request mocked."""

import json
from unittest import TestCase, mock

from espn_api.baseball import League
from espn_api.baseball.activity import Activity
from espn_api.baseball.box_score import H2HCategoryBoxScore
from espn_api.baseball.team import Team
from espn_api.requests.espn_requests import EspnFantasyRequests
from tests.baseball.unit.test_player import _make_player_data
from tests.baseball.unit.test_settings import _make_settings_data
from tests.baseball.unit.test_team import _make_team_data


def _matchup(period, home_id, away_id):
    return {
        "matchupPeriodId": period,
        "home": {"teamId": home_id, "totalPoints": 6.0},
        "away": {"teamId": away_id, "totalPoints": 4.0},
        "winner": "HOME",
    }


def _league_data():
    settings = _make_settings_data()
    settings["scheduleSettings"]["divisions"] = [{"id": 0, "name": "East"}]
    home = _make_team_data(team_id=1)
    home["logo"] = "https://example.com/logo.png"
    home["roster"] = {"entries": [_make_player_data()]}
    away = _make_team_data(team_id=2)
    # No name: the team falls back to "<location> <nickname>".
    del away["name"]
    away["location"] = "River"
    away["nickname"] = "Cats"
    away["roster"] = {"entries": []}
    return {
        "seasonId": 2023,
        "scoringPeriodId": 40,
        "status": {
            "currentMatchupPeriod": 3,
            "firstScoringPeriod": 1,
            "finalScoringPeriod": 180,
            "previousSeasons": [2022],
        },
        "settings": settings,
        "members": [],
        "teams": [home, away],
        "schedule": [_matchup(1, 1, 2), _matchup(2, 2, 1)],
    }


class BaseballLeagueLoadTest(TestCase):
    def setUp(self):
        players = [{"id": 1234, "fullName": "Test Player"}]
        patches = [
            mock.patch.object(
                EspnFantasyRequests, "get_league", return_value=_league_data()
            ),
            mock.patch.object(EspnFantasyRequests, "get_league_draft", return_value={}),
            mock.patch.object(
                EspnFantasyRequests, "get_pro_players", return_value=players
            ),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)
        self.league = League(league_id=1, year=2023)

    def test_teams_are_built_and_linked_into_each_schedule(self):
        home, away = self.league.teams

        self.assertIsInstance(home, Team)
        self.assertEqual(repr(home), "Team(Test Team)")
        self.assertEqual(repr(away), "Team(River Cats)")
        self.assertEqual(home.logo_url, "https://example.com/logo.png")
        self.assertEqual(home.division_name, "East")
        self.assertEqual([p.name for p in home.roster], ["Test Player"])

        self.assertEqual(len(home.schedule), 2)
        for team in (home, away):
            for matchup in team.schedule:
                self.assertEqual({matchup.home_team, matchup.away_team}, {home, away})

    def test_scoring_type_picks_the_box_score_class(self):
        self.assertEqual(self.league.scoring_type, "H2H_CATEGORY")
        self.assertIs(self.league._box_score_class, H2HCategoryBoxScore)

    def test_recent_activity_filters_by_message_type(self):
        with mock.patch.object(
            EspnFantasyRequests, "league_get", return_value={"topics": []}
        ) as league_get:
            self.league.recent_activity(msg_type="WAIVER")

        filters = json.loads(league_get.call_args.kwargs["headers"]["x-fantasy-filter"])
        self.assertEqual(
            filters["topics"]["filterIncludeMessageTypeIds"]["value"], [180]
        )

    def test_free_agents_adds_position_id_to_slot_filter(self):
        with mock.patch.object(
            EspnFantasyRequests, "league_get", return_value={"players": []}
        ) as league_get:
            self.assertEqual(self.league.free_agents(position="C", position_id=19), [])

        filters = json.loads(league_get.call_args.kwargs["headers"]["x-fantasy-filter"])
        self.assertEqual(filters["players"]["filterSlotIds"]["value"], [0, 19])

    def test_free_agents_before_2019_raises(self):
        self.league.year = 2018

        with self.assertRaisesRegex(Exception, "free agents"):
            self.league.free_agents()


class BaseballActivityTest(TestCase):
    def test_trade_and_drop_messages_use_the_right_team(self):
        teams = {1: "Team(A)", 2: "Team(B)"}
        data = {
            "date": 1,
            "messages": [
                {"messageTypeId": 244, "from": 1, "to": 2, "targetId": 5},
                {"messageTypeId": 239, "for": 2, "targetId": 6},
            ],
        }

        activity = Activity(data, {5: "Traded Guy"}, teams.get)

        self.assertEqual(
            activity.actions,
            [("Team(A)", "TRADED", "Traded Guy"), ("Team(B)", "DROPPED", "")],
        )
        self.assertEqual(
            repr(activity), "Activity((Team(A),TRADED,Traded Guy) (Team(B),DROPPED,))"
        )
