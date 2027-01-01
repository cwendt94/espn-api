from abc import ABC
from typing import Any, Callable, Dict, List, Tuple

from .constant import STATS_MAP

from .box_player import BoxPlayer


class BoxScore(ABC):
    """ """

    def __init__(self, data: Dict[str, Any], scoring_period: int) -> None:
        self.winner: str = data.get("winner", "UNDECIDED")
        # Team objects once the League links them (team ids, or 0 for a bye)
        self.home_team: Any = data.get("home", {}).get("teamId", 0)
        self.away_team: Any = data.get("away", {}).get("teamId", 0)
        self.scoring_period: int = scoring_period

    def __repr__(self) -> str:
        away_team = self.away_team or "BYE"
        home_team = self.home_team or "BYE"
        return f"Box Score({away_team} at {home_team})"

    def _get_player_lineup(
        self,
        team: str,
        data: Dict[str, Any],
        pro_schedule: Dict[int, Any],
        by_matchup: bool,
        year: int,
    ) -> List[BoxPlayer]:
        if team not in data:
            return []

        roster_key = (
            "rosterForMatchupPeriod" if by_matchup else "rosterForCurrentScoringPeriod"
        )
        roster = data[team].get(roster_key, {})
        lineup = [
            BoxPlayer(player, pro_schedule, year, self.scoring_period)
            for player in roster.get("entries", [])
        ]

        return lineup


class H2HPointsBoxScore(BoxScore):
    def __init__(
        self,
        data: Dict[str, Any],
        pro_schedule: Dict[int, Any],
        by_matchup: bool,
        year: int,
        scoring_period: int = 0,
    ) -> None:
        super().__init__(data, scoring_period)

        self.home_score, self.home_projected, self.home_lineup = self._get_team_data(
            "home", data, pro_schedule, by_matchup, year
        )

        self.away_score, self.away_projected, self.away_lineup = self._get_team_data(
            "away", data, pro_schedule, by_matchup, year
        )

    def _get_team_data(
        self,
        team: str,
        data: Dict[str, Any],
        pro_schedule: Dict[int, Any],
        by_matchup: bool,
        year: int,
    ) -> Tuple[float, float, List[BoxPlayer]]:
        if team not in data:
            return (0, -1, [])

        team_projected: float = -1
        roster_key = (
            "rosterForMatchupPeriod" if by_matchup else "rosterForCurrentScoringPeriod"
        )
        team_roster = data[team].get(roster_key, {})
        if "totalPointsLive" in data[team] and by_matchup:
            team_score = round(data[team]["totalPointsLive"], 2)
            team_projected = round(data[team].get("totalProjectedPointsLive", -1), 2)
        else:
            team_score = round(team_roster.get("appliedStatTotal", 0), 2)
        lineup = self._get_player_lineup(team, data, pro_schedule, by_matchup, year)

        return (team_score, team_projected, lineup)


class H2HCategoryBoxScore(BoxScore):
    def __init__(
        self,
        data: Dict[str, Any],
        pro_schedule: Dict[int, Any],
        by_matchup: bool,
        year: int,
        scoring_period: int = 0,
    ) -> None:
        super().__init__(data, scoring_period)

        (
            self.home_wins,
            self.home_ties,
            self.home_losses,
            self.home_stats,
            self.home_lineup,
        ) = self._get_team_data("home", data, pro_schedule, by_matchup, year)

        (
            self.away_wins,
            self.away_ties,
            self.away_losses,
            self.away_stats,
            self.away_lineup,
        ) = self._get_team_data("away", data, pro_schedule, by_matchup, year)

    def _get_team_data(
        self,
        team: str,
        data: Dict[str, Any],
        pro_schedule: Dict[int, Any],
        by_matchup: bool,
        year: int,
    ) -> Tuple[int, int, int, Dict[str, Dict[str, Any]], List[BoxPlayer]]:
        if team not in data:
            return (0, 0, 0, {}, [])
        cumulative_score = data[team].get("cumulativeScore", {})
        team_wins = cumulative_score.get("wins", 0)
        team_ties = cumulative_score.get("ties", 0)
        team_losses = cumulative_score.get("losses", 0)

        team_stats: Dict[str, Dict[str, Any]] = {}
        for stat_key, stat_dict in cumulative_score.get("scoreByStat", {}).items():
            team_stats[STATS_MAP.get(stat_key, stat_key)] = {
                "value": stat_dict["score"],
                "result": stat_dict["result"],
            }

        lineup = self._get_player_lineup(team, data, pro_schedule, by_matchup, year)

        return (team_wins, team_ties, team_losses, team_stats, lineup)


# helper function to get correct box score class
ScoringType: Dict[str, Callable[..., BoxScore]] = {
    "H2H_POINTS": H2HPointsBoxScore,
    "H2H_CATEGORY": H2HCategoryBoxScore,
    "H2H_MOST_CATEGORIES": H2HCategoryBoxScore,
}
get_box_scoring_type_class: Callable[[Any], Callable[..., BoxScore]] = (
    lambda scoring_type: ScoringType.get(scoring_type, H2HPointsBoxScore)
)
