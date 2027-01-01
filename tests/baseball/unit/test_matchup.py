from unittest import TestCase

from espn_api.baseball.matchup import Matchup


def _side(team_id, wins=None, ties=0):
    side = {"teamId": team_id, "totalPoints": 10.0}
    if wins is not None:
        side["cumulativeScore"] = {
            "wins": wins,
            "ties": ties,
            "scoreByStat": {"5": {"score": 1.0}},
        }
    return side


class MatchupTest(TestCase):
    def test_repr_without_live_scores(self):
        matchup = Matchup({"home": _side(1), "away": _side(2), "winner": "HOME"})

        self.assertIsNone(matchup.home_team_live_score)
        self.assertEqual(repr(matchup), "Matchup(1, 2)")

    def test_repr_with_live_scores(self):
        matchup = Matchup(
            {
                "home": _side(1, wins=5, ties=1),
                "away": _side(2, wins=3),
                "winner": "UNDECIDED",
            }
        )

        self.assertEqual(matchup.home_team_live_score, 5.5)
        self.assertEqual(repr(matchup), "Matchup(1 5.5 - 3.0 2)")
