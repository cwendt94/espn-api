from typing import Any, Dict, List, Optional

from .player import Player
from .constant import PLAYER_STATS_MAP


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
        self.move_to_ir: int = data.get("transactionCounter", {}).get("moveToIR", 0)
        self.playoff_pct: float = (
            data.get("currentSimulationResults", {}).get("playoffPct", 0) * 100
        )
        self.draft_projected_rank: int = data.get("draftDayProjectedRank", 0)
        self.streak_length: int = data["record"]["overall"]["streakLength"]
        self.streak_type: str = data["record"]["overall"]["streakType"]
        self.standing: int = data["playoffSeed"]
        self.final_standing: Optional[int] = data.get("rankFinal") or data.get(
            "rankCalculatedFinal"
        )
        self.waiver_rank: int = data.get("waiverRank", 0)
        self.logo_url: str
        if "logo" in data:
            self.logo_url = data["logo"]
        else:
            self.logo_url = ""
        self.roster: List[Player] = []
        # Opponent Team objects by week (team ids until the League links them)
        self.schedule: List[Any] = []
        self.scores: List[Optional[float]] = []
        self.outcomes: List[str] = []
        self.mov: List[float] = []
        self._fetch_schedule(schedule)
        self._fetch_roster(roster, year, kwargs.get("pro_schedule"))
        self.owners: List[Dict[str, Any]] = kwargs.get("owners", [])
        self.stats: Dict[Any, Any] = {
            PLAYER_STATS_MAP.get(int(i), i): j
            for i, j in data.get("valuesByStat", {}).items()
        }

    def __repr__(self) -> str:
        return "Team(%s)" % (self.team_name,)

    def _fetch_roster(
        self,
        data: Dict[str, Any],
        year: int,
        pro_schedule: Optional[Dict[int, Any]] = None,
    ) -> None:
        """Fetch teams roster"""
        self.roster.clear()
        roster = data.get("entries", [])

        for player in roster:
            self.roster.append(Player(player, year, pro_schedule))

    def _fetch_schedule(self, data: List[Dict[str, Any]]) -> None:
        """Fetch schedule and scores for team"""

        for matchup in data:
            home_team = matchup.get("home", {})
            away_team = matchup.get("away", {})
            home_id = home_team.get("teamId", -1)
            away_id = away_team.get("teamId", -1)

            if self.team_id in (home_id, away_id):
                # find if current team is home or away
                current_team, opponent_id, away = (
                    (home_team, away_id, False)
                    if home_id == self.team_id
                    else (away_team, home_id, True)
                )
                # if bye week set opponent id to self
                if opponent_id == -1:
                    opponent_id = self.team_id

                score = current_team.get("totalPoints")
                self.outcomes.append(self._get_winner(matchup["winner"], away))
                self.scores.append(score)
                self.schedule.append(opponent_id)

    def _get_winner(self, winner: str, is_away: bool) -> str:
        if winner == "UNDECIDED":
            return "U"
        elif winner == "TIE":
            return "T"
        elif (is_away and winner == "AWAY") or (not is_away and winner == "HOME"):
            return "W"
        else:
            return "L"

    def get_player_name(self, playerId: int) -> str:
        for player in self.roster:
            if player.playerId == playerId:
                return player.name
        return ""
