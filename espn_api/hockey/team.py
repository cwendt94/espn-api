from typing import Any, Dict, List, Optional

from .constant import STATS_MAP
from .matchup import Matchup
from .player import Player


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
        self.owner: str = "None"
        self.logo_url: str = ""
        self.stats: Optional[Dict[str, Any]] = None
        self.standing: int = data["playoffSeed"]
        self.final_standing: Optional[int] = data.get("rankFinal") or data.get(
            "rankCalculatedFinal"
        )
        self.roster: List[Player] = []
        self.schedule: List[Matchup] = []
        self.year: int = year

        if "valuesByStat" in data:
            self.stats = {STATS_MAP[i]: j for i, j in data["valuesByStat"].items()}
        if "logo" in data:
            self.logo_url = data["logo"]

        self._fetch_roster(roster)
        self._fetch_schedule(schedule)
        self.owners: List[Dict[str, Any]] = kwargs.get("owners", [])

    def __repr__(self) -> str:
        return "Team(%s)" % (self.team_name,)

    def _fetch_roster(self, data: Dict[str, Any]) -> None:
        """Fetch teams roster"""
        self.roster.clear()
        roster = data["entries"]

        for player in roster:
            self.roster.append(Player(player))

    def _fetch_schedule(self, data: List[Dict[str, Any]]) -> None:
        """Fetch schedule and scores for team"""
        for match in data:
            if "away" in match.keys():
                if match["away"]["teamId"] == self.team_id:
                    new_match = Matchup(match)
                    setattr(new_match, "away_team", self)
                    self.schedule.append(new_match)
                elif match["home"]["teamId"] == self.team_id:
                    new_match = Matchup(match)
                    setattr(new_match, "home_team", self)
                    self.schedule.append(new_match)
