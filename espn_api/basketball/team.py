from typing import Any, Dict, List, Optional

from .player import Player
from .matchup import Matchup
from .constant import STATS_MAP


class Team(object):
    """Teams are part of the league"""

    def __init__(
        self,
        data: Dict[str, Any],
        roster: Dict[str, Any],
        schedule: List[Dict[str, Any]],
        year: int,
        **kwargs: Any,
    ) -> None:
        self.team_id: int = data["id"]
        self.team_abbrev: str = data["abbrev"]
        self.team_name: str = data.get("name", "Unknown")
        if self.team_name == "Unknown":
            self.team_name = "%s %s" % (
                data.get("location", "Unknown"),
                data.get("nickname", "Unknown"),
            )
        self.division_id: int = data["divisionId"]
        self.division_name: str = ""  # set by caller
        self.wins: int = data["record"]["overall"]["wins"]
        self.losses: int = data["record"]["overall"]["losses"]
        self.ties: int = data["record"]["overall"]["ties"]
        self.points_for: float = data["record"]["overall"]["pointsFor"]
        self.points_against: float = round(
            data["record"]["overall"]["pointsAgainst"], 2
        )
        self.acquisitions: int = data.get("transactionCounter", {}).get(
            "acquisitions", 0
        )
        self.acquisition_budget_spent: int = data.get("transactionCounter", {}).get(
            "acquisitionBudgetSpent", 0
        )
        self.drops: int = data.get("transactionCounter", {}).get("drops", 0)
        self.trades: int = data.get("transactionCounter", {}).get("trades", 0)
        self.logo_url: str = ""
        self.stats: Optional[Dict[str, Any]] = None
        self.standing: int = data["playoffSeed"]
        self.final_standing: Optional[int] = data.get("rankFinal") or data.get(
            "rankCalculatedFinal"
        )
        self.roster: List[Player] = []
        self.schedule: List[Matchup] = []

        if "valuesByStat" in data:
            self.stats = {
                STATS_MAP.get(i, i): j for i, j in data["valuesByStat"].items()
            }
        if "logo" in data:
            self.logo_url = data["logo"]

        self._fetch_roster(roster, year, kwargs.get("pro_schedule"))
        self._fetch_schedule(schedule)
        self.owners: List[Dict[str, Any]] = kwargs.get("owners", [])

    def __repr__(self) -> str:
        return f"Team({self.team_name})"

    def _fetch_roster(
        self,
        data: Dict[str, Any],
        year: int,
        pro_schedule: Optional[Dict[int, Any]] = None,
    ) -> None:
        """Fetch teams roster"""
        self.roster.clear()
        roster = data["entries"]

        for player in roster:
            self.roster.append(Player(player, year, pro_schedule))

    def _fetch_schedule(self, data: List[Dict[str, Any]]) -> None:
        """Fetch schedule and scores for team"""
        for match in data:
            if "away" in match.keys():
                if match.get("away", {}).get("teamId", -1) == self.team_id:
                    new_match = Matchup(match)
                    setattr(new_match, "away_team", self)
                    self.schedule.append(new_match)
                elif match.get("home", {}).get("teamId", -1) == self.team_id:
                    new_match = Matchup(match)
                    setattr(new_match, "home_team", self)
                    self.schedule.append(new_match)
