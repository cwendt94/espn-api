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
        self.points_against: float = data["record"]["overall"]["pointsAgainst"]
        self.streak_length: int = data["record"]["overall"]["streakLength"]
        self.streak_type: str = data["record"]["overall"]["streakType"]
        self.home_wins: int = data["record"]["home"]["wins"]
        self.home_losses: int = data["record"]["home"]["losses"]
        self.home_ties: int = data["record"]["home"]["ties"]
        self.away_wins: int = data["record"]["away"]["wins"]
        self.away_losses: int = data["record"]["away"]["losses"]
        self.away_ties: int = data["record"]["away"]["ties"]
        self.division_wins: int = data["record"]["division"]["wins"]
        self.division_losses: int = data["record"]["division"]["losses"]
        self.division_ties: int = data["record"]["division"]["ties"]
        self.current_projected_rank: Optional[int] = data.get("currentProjectedRank")
        self.waiver_rank: Optional[int] = data.get("waiverRank")
        self.points: float = data.get("points", 0)
        self.logo_url: str = ""
        self.standing: int = data["playoffSeed"]
        self.final_standing: Optional[int] = data.get("rankFinal") or data.get(
            "rankCalculatedFinal"
        )
        self.roster: List[Player] = []
        self.schedule: List[Matchup] = []
        if "logo" in data:
            self.logo_url = data["logo"]

        self._fetch_roster(roster, year)
        self._fetch_schedule(schedule)
        self.owners: List[Dict[str, Any]] = kwargs.get("owners", [])

    def __repr__(self) -> str:
        return f"Team({self.team_name})"

    def _fetch_roster(self, data: Dict[str, Any], year: int) -> None:
        """Fetch teams roster"""
        self.roster.clear()
        roster = data["entries"]

        for player in roster:
            self.roster.append(Player(player, year))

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
