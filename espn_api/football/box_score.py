from typing import Any, Dict, List, Optional, Tuple

from .box_player import BoxPlayer


class BoxScore(object):
    """ """

    def __init__(
        self,
        data: Dict[str, Any],
        pro_schedule: Dict[int, Tuple[int, int]],
        positional_rankings: Dict[str, Dict[str, int]],
        week: int,
        year: int,
        player_team_cache: Optional[Dict[int, int]] = None,
    ) -> None:
        self.matchup_type: str = data.get("playoffTierType", "NONE")
        self.is_playoff: bool = self.matchup_type != "NONE"
        # Team objects once the League links them (team ids, or None for a bye)
        self.home_team: Any
        self.away_team: Any
        self.home_score: float
        self.away_score: float
        self.home_projected: float
        self.away_projected: float
        self.home_lineup: List[BoxPlayer]
        self.away_lineup: List[BoxPlayer]

        self.home_team, self.home_score, self.home_projected, self.home_lineup = (
            self._get_team_data(
                "home",
                data,
                pro_schedule,
                positional_rankings,
                week,
                year,
                player_team_cache,
            )
        )
        self.home_projected = self._get_projected_score(
            self.home_projected, self.home_lineup
        )

        self.away_team, self.away_score, self.away_projected, self.away_lineup = (
            self._get_team_data(
                "away",
                data,
                pro_schedule,
                positional_rankings,
                week,
                year,
                player_team_cache,
            )
        )
        self.away_projected = self._get_projected_score(
            self.away_projected, self.away_lineup
        )

    def __repr__(self) -> str:
        away_team = self.away_team or "BYE"
        home_team = self.home_team or "BYE"
        return f"Box Score({away_team} at {home_team})"

    def _get_projected_score(
        self, projected_score: float, lineup: List[BoxPlayer]
    ) -> float:
        if projected_score != -1:
            return projected_score
        projected_score = 0
        for player in lineup:
            if player.slot_position != "BE" and player.slot_position != "IR":
                projected_score += player.projected_points
        return projected_score

    def _get_team_data(
        self,
        team: str,
        data: Dict[str, Any],
        pro_schedule: Dict[int, Tuple[int, int]],
        positional_rankings: Dict[str, Dict[str, int]],
        week: int,
        year: int,
        player_team_cache: Optional[Dict[int, int]] = None,
    ) -> Tuple[Optional[int], float, float, List[BoxPlayer]]:
        if team not in data:
            return (None, 0, -1, [])

        team_id = data[team]["teamId"]
        team_projected: float = -1
        if "totalPointsLive" in data[team]:
            team_score = round(data[team]["totalPointsLive"], 2)
            team_projected = round(data[team].get("totalProjectedPointsLive", -1), 2)
        else:
            team_score = round(data[team]["totalPoints"], 2)
        team_roster = data[team]["rosterForCurrentScoringPeriod"]["entries"]
        team_lineup = [
            BoxPlayer(
                player, pro_schedule, positional_rankings, week, year, player_team_cache
            )
            for player in team_roster
        ]

        return (team_id, team_score, team_projected, team_lineup)
