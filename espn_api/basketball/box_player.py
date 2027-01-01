from .constant import POSITION_MAP, PRO_TEAM_MAP, STATS_MAP
from .player import Player
from datetime import datetime, timedelta
from typing import Any, Dict


class BoxPlayer(Player):
    """player with extra data from a matchup"""

    def __init__(
        self,
        data: Dict[str, Any],
        pro_schedule: Dict[int, Any],
        year: int,
        scoring_period: int,
    ) -> None:
        super(BoxPlayer, self).__init__(data, year, pro_schedule)
        self.slot_position: str = "FA"
        self.pro_opponent: str = "None"  # professional team playing against
        self.game_played: int = 100  # 0-100 for percent of game played
        self.points: float = 0
        self.points_breakdown: Dict[str, Any] = {}

        if "lineupSlotId" in data:
            self.slot_position = POSITION_MAP[data["lineupSlotId"]]

        player = (
            data["playerPoolEntry"]["player"]
            if "playerPoolEntry" in data
            else data["player"]
        )
        pro_id = player["proTeamId"]
        if pro_id in pro_schedule and str(scoring_period) in pro_schedule[pro_id]:
            game = pro_schedule[pro_id][str(scoring_period)][0]
            opp_id = (
                game["awayProTeamId"]
                if game["awayProTeamId"] != player["proTeamId"]
                else game["homeProTeamId"]
            )
            self.game_played = (
                100
                if datetime.now()
                > datetime.fromtimestamp(game["date"] / 1000.0) + timedelta(hours=3)
                else 0
            )
            self.pro_opponent = PRO_TEAM_MAP[opp_id]

        player_stats = player.get("stats", [])
        for stats in player_stats:
            stats_breakdown = stats.get("appliedStats") or stats.get("stats", {})
            breakdown = {STATS_MAP.get(k, k): v for (k, v) in stats_breakdown.items()}
            points = round(stats.get("appliedTotal", 0), 2)
            self.points = points
            self.points_breakdown = breakdown

    def __repr__(self) -> str:
        return f"Player({self.name}, points:{self.points})"
