"""Standings tiebreaker helpers, power points and small football models."""

from types import SimpleNamespace
from unittest import TestCase, mock

from espn_api.football.activity import Activity
from espn_api.football.helper import (
    build_division_record_dict,
    build_h2h_dict,
    sort_by_head_to_head,
    sort_team_data_list,
    sort_by_win_pct,
)
from espn_api.football.matchup import Matchup
from espn_api.football.utils import power_points


def _team(team_id, division_id=0):
    return SimpleNamespace(team_id=team_id, division_id=division_id)


def _team_data(team, schedule, outcomes, win_pct=0.5):
    return {
        "team": team,
        "team_id": team.team_id,
        "division_id": team.division_id,
        "schedule": schedule,
        "outcomes": outcomes,
        "win_pct": win_pct,
    }


class HelperTest(TestCase):
    def test_division_record_counts_ties_as_half_and_skips_bye_weeks(self):
        a, b = _team(1), _team(2)
        # Week 1 is a bye for team 1 (opponent is itself), week 2 is a tie.
        data = [
            _team_data(a, [a, b], ["W", "T"]),
            _team_data(b, [b, a], ["L", "T"]),
        ]

        records = build_division_record_dict(data)

        self.assertEqual(records, {1: 0.5, 2: 0.5})

    def test_h2h_counts_ties_as_half(self):
        a, b = _team(1), _team(2)
        data = [
            _team_data(a, [b, b], ["W", "T"]),
            _team_data(b, [a, a], ["L", "T"]),
        ]

        h2h = build_h2h_dict(data)

        self.assertEqual(h2h[1][2], {"h2h_wins": 1.5, "h2h_games": 2})
        self.assertEqual(h2h[2][1], {"h2h_wins": 0.5, "h2h_games": 2})

    def test_head_to_head_is_skipped_when_teams_played_unevenly(self):
        a, b, c = _team(1), _team(2), _team(3)
        # a played b twice and c once; b and c never met.
        data = [
            _team_data(a, [b, b, c], ["W", "W", "L"]),
            _team_data(b, [a, a], ["L", "L"]),
            _team_data(c, [a], ["W"]),
        ]

        result = sort_by_head_to_head(data)

        self.assertEqual([d["team_id"] for d in result], [1, 2, 3])
        self.assertEqual([d["h2h_wins"] for d in result], [0, 0, 0])

    def test_sort_team_data_list_without_tiebreakers_keeps_order(self):
        data = [_team_data(_team(2), [], []), _team_data(_team(1), [], [])]

        self.assertEqual(sort_team_data_list(data, []), data)

    def test_sort_team_data_list_applies_the_first_tiebreaker(self):
        data = [
            _team_data(_team(1), [], [], win_pct=0.25),
            _team_data(_team(2), [], [], win_pct=0.75),
        ]

        result = sort_team_data_list(data, [(sort_by_win_pct, "win_pct")])

        self.assertEqual([d["team_id"] for d in result], [2, 1])

    def test_power_points_treats_week_zero_as_week_one(self):
        strong = SimpleNamespace(scores=[110.0, 90.0], mov=[10.0, 20.0])
        weak = SimpleNamespace(scores=[90.0, 100.0], mov=[-10.0, 5.0])

        result = power_points([2.0, 1.0], [weak, strong], 0)

        # Only week 1 counts: 2*0.8 + 90*0.15 - 10*0.05 and 1*0.8 + 110*0.15 + 10*0.05
        self.assertEqual(result, [("17.80", strong), ("14.60", weak)])


class MatchupTest(TestCase):
    def test_bye_week_matchup_has_no_away_team(self):
        matchup = Matchup({"home": {"teamId": 3, "totalPoints": 101.5}})
        matchup.home_team = "Team(Home)"

        self.assertEqual(matchup._away_team_id, 0)
        self.assertEqual(matchup.away_score, 0)
        self.assertEqual(repr(matchup), "Matchup(Team(Home), N/A)")


class ActivityTest(TestCase):
    def setUp(self):
        self.player = SimpleNamespace(playerId=55, name="Traded Guy")
        self.from_team = SimpleNamespace(team_id=1, roster=[])
        self.to_team = SimpleNamespace(team_id=2, roster=[self.player])
        self.teams = {1: self.from_team, 2: self.to_team}

    def test_trade_finds_player_on_receiving_team(self):
        data = {
            "date": 1,
            "messages": [{"messageTypeId": 244, "from": 1, "to": 2, "targetId": 55}],
        }
        player_info = mock.Mock()

        activity = Activity(data, {}, self.teams.get, player_info)

        self.assertEqual(
            activity.actions,
            [
                (self.from_team, "TRADE_SENT", self.player, 0),
                (self.to_team, "TRADE_RECEIVED", self.player, 0),
            ],
        )
        player_info.assert_not_called()

    def test_trade_falls_back_to_player_info_then_player_id(self):
        data = {
            "date": 1,
            "messages": [
                {"messageTypeId": 244, "from": 1, "to": 2, "targetId": 77},
                {"messageTypeId": 244, "from": 1, "to": 2, "targetId": 88},
            ],
        }
        found = SimpleNamespace(playerId=77, name="Looked Up")
        player_info = mock.Mock(
            side_effect=lambda playerId: found if playerId == 77 else None
        )

        activity = Activity(data, {}, self.teams.get, player_info)

        players = [action[2] for action in activity.actions]
        self.assertEqual(players, [found, found, 88, 88])

    def test_non_trade_falls_back_to_player_id(self):
        data = {
            "date": 1,
            "messages": [{"messageTypeId": 178, "to": 1, "targetId": 99}],
        }

        activity = Activity(data, {}, self.teams.get, mock.Mock(return_value=None))

        self.assertEqual(activity.actions, [(self.from_team, "FA ADDED", 99, 0)])

    def test_trade_finds_player_on_sending_team(self):
        other = SimpleNamespace(playerId=1, name="Someone Else")
        self.from_team.roster = [other, self.player]
        data = {
            "date": 1,
            "messages": [{"messageTypeId": 244, "from": 1, "to": 2, "targetId": 55}],
        }

        activity = Activity(data, {}, self.teams.get, mock.Mock())

        self.assertEqual(
            activity.actions[0], (self.from_team, "TRADE_SENT", self.player, 0)
        )
