from typing import Any, Dict, Tuple

from .team import Team


class Matchup(object):
    """Creates Matchup instance"""

    def __init__(self, data: Dict[str, Any]) -> None:
        self.matchup_type: str = data.get("playoffTierType", "NONE")
        self.is_playoff: bool = self.matchup_type != "NONE"
        self._home_team_id, self.home_score = self._fetch_matchup_info(data, "home")
        self._away_team_id, self.away_score = self._fetch_matchup_info(data, "away")
        self.home_team: Team
        self.away_team: Team

    def __repr__(self) -> str:
        if hasattr(self, "away_team"):
            return f"Matchup({self.home_team}, {self.away_team})"
        else:
            return f"Matchup({self.home_team}, N/A)"

    def _fetch_matchup_info(self, data: Dict[str, Any], team: str) -> Tuple[int, float]:
        """Fetch info for matchup"""
        if team not in data:
            return (0, 0)
        team_id = data[team]["teamId"]
        team_score = data[team]["totalPoints"]

        return (team_id, team_score)
