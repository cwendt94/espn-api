from typing import Any, Dict, Optional

from .constant import STATS_MAP


class Matchup(object):
    """Creates Matchup instance"""

    def __init__(self, data: Dict[str, Any]) -> None:
        self.home_team_live_score: Optional[float] = None
        self.away_team_live_score: Optional[float] = None
        self._fetch_matchup_info(data)

    def __repr__(self) -> str:
        # TODO: use final score when that's available?
        # writing this too early to see if data['home']['totalPoints'] is final score
        # it might also be used for points leagues instead of category leagues
        if not self.away_team_live_score or self.home_team_live_score is None:
            return f"Matchup({self.home_team}, {self.away_team})"
        else:
            return f"Matchup({self.home_team} {round(self.home_team_live_score, 1)} - {round(self.away_team_live_score, 1)} {self.away_team})"

    def _fetch_matchup_info(self, data: Dict[str, Any]) -> None:
        """Fetch info for matchup"""
        # Team objects once the League links them (team ids before that)
        self.home_team: Any = data["home"]["teamId"]
        self.home_final_score: float = data["home"]["totalPoints"]
        self.away_team: Any = data["away"]["teamId"]
        self.away_final_score: float = data["away"]["totalPoints"]
        self.winner: str = data["winner"]
        # Category results by stat name, when the league tracks categories
        self.home_team_cats: Optional[Dict[str, Dict[str, Any]]] = None
        self.away_team_cats: Optional[Dict[str, Dict[str, Any]]] = None

        # if stats are available
        if (
            "cumulativeScore" in data["home"].keys()
            and data["home"]["cumulativeScore"]["scoreByStat"]
        ):

            self.home_team_live_score = (
                data["home"]["cumulativeScore"]["wins"]
                + data["home"]["cumulativeScore"]["ties"] / 2
            )
            self.away_team_live_score = (
                data["away"]["cumulativeScore"]["wins"]
                + data["away"]["cumulativeScore"]["ties"] / 2
            )

            self.home_team_cats = {
                STATS_MAP[i]: {
                    "score": data["home"]["cumulativeScore"]["scoreByStat"][i]["score"],
                    "result": data["home"]["cumulativeScore"]["scoreByStat"][i][
                        "result"
                    ],
                }
                for i in data["home"]["cumulativeScore"]["scoreByStat"].keys()
            }

            self.away_team_cats = {
                STATS_MAP[i]: {
                    "score": data["away"]["cumulativeScore"]["scoreByStat"][i]["score"],
                    "result": data["away"]["cumulativeScore"]["scoreByStat"][i][
                        "result"
                    ],
                }
                for i in data["away"]["cumulativeScore"]["scoreByStat"].keys()
            }
