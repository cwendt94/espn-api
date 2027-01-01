from .constant import NINE_CAT_STATS, POSITION_MAP, PRO_TEAM_MAP, STATS_MAP, STAT_ID_MAP
from .transaction import Transaction
from espn_api.utils.utils import json_parsing
from espn_api.utils.trade_fill import player_transactions
from datetime import date, datetime
from functools import cached_property
from typing import Any, Callable, Dict, List, Optional, Union


class Player(object):
    """Player are part of team"""

    def __init__(
        self,
        data: Dict[str, Any],
        year: int,
        pro_team_schedule: Optional[Dict[int, Any]] = None,
        news: Any = None,
        player_map: Optional[Dict[Any, Any]] = None,
        get_team_data: Optional[Callable[[Any], Any]] = None,
    ) -> None:
        self.name: str = json_parsing(data, "fullName")
        self.playerId: int = json_parsing(data, "id")
        self.year: int = year
        self.position: str = POSITION_MAP[json_parsing(data, "defaultPositionId") - 1]
        self.lineupSlot: str = POSITION_MAP.get(data.get("lineupSlotId"), "")
        self.eligibleSlots: List[str] = [
            POSITION_MAP[pos] for pos in json_parsing(data, "eligibleSlots")
        ]
        self.acquisitionType: str = json_parsing(data, "acquisitionType")
        self.proTeam: str = PRO_TEAM_MAP[json_parsing(data, "proTeamId")]
        self.injuryStatus: str = json_parsing(data, "injuryStatus")
        self.posRank: int = json_parsing(data, "positionalRanking")
        # Stats by split (for example "2024_total", "2024_projected" or a
        # scoring period)
        self.stats: Dict[str, Dict[str, Any]] = {}
        # Pro opponent and game date by scoring period
        self.schedule: Dict[str, Dict[str, Any]] = {}
        # News items when news was requested, otherwise an empty dict
        self.news: Union[Dict[str, Any], List[Dict[str, Any]]] = {}
        expected_return_date = json_parsing(data, "expectedReturnDate")
        self.expected_return_date: Optional[date] = (
            datetime(*expected_return_date).date() if expected_return_date else None
        )

        if pro_team_schedule:
            pro_team_id = json_parsing(data, "proTeamId")
            pro_team = pro_team_schedule.get(pro_team_id, {})
            for key in pro_team:
                game = pro_team[key][0]
                team = (
                    game["awayProTeamId"]
                    if game["awayProTeamId"] != pro_team_id
                    else game["homeProTeamId"]
                )
                self.schedule[key] = {
                    "team": PRO_TEAM_MAP[team],
                    "date": datetime.fromtimestamp(game["date"] / 1000.0),
                }

        if news:
            news_feed = news.get("news", {}).get("feed", [])
            self.news = [
                {
                    "published": item.get("published", ""),
                    "headline": item.get("headline", ""),
                    "story": item.get("story", ""),
                }
                for item in news_feed
            ]

        # add available stats

        player = (
            data["playerPoolEntry"]["player"]
            if "playerPoolEntry" in data
            else data["player"]
        )
        self.injuryStatus = player.get("injuryStatus", self.injuryStatus)
        self.injured: bool = player.get("injured", False)

        for split in player.get("stats", []):
            if split["seasonId"] == year:
                id = self._stat_id_pretty(split["id"], split["scoringPeriodId"])
                applied_total = split.get("appliedTotal", 0)
                applied_avg = round(split.get("appliedAverage", 0), 2)
                game = self.schedule.get(id, {})
                self.stats[id] = dict(
                    applied_total=applied_total,
                    applied_avg=applied_avg,
                    team=game.get("team", None),
                    date=game.get("date", None),
                )
                if split.get("stats"):
                    if "averageStats" in split.keys():
                        self.stats[id]["avg"] = {
                            STATS_MAP.get(i, i): split["averageStats"][i]
                            for i in split["averageStats"].keys()
                            if STATS_MAP.get(i) != ""
                        }
                        self.stats[id]["total"] = {
                            STATS_MAP.get(i, i): split["stats"][i]
                            for i in split["stats"].keys()
                            if STATS_MAP.get(i) != ""
                        }
                    else:
                        self.stats[id]["avg"] = None
                        self.stats[id]["total"] = {
                            STATS_MAP.get(i, i): split["stats"][i]
                            for i in split["stats"].keys()
                            if STATS_MAP.get(i) != ""
                        }
        self.total_points: float = self.stats.get(f"{year}_total", {}).get(
            "applied_total", 0
        )
        self.avg_points: float = self.stats.get(f"{year}_total", {}).get(
            "applied_avg", 0
        )
        self.projected_total_points: float = self.stats.get(
            f"{year}_projected", {}
        ).get("applied_total", 0)
        self.projected_avg_points: float = self.stats.get(f"{year}_projected", {}).get(
            "applied_avg", 0
        )
        self.transactions: List[Transaction] = player_transactions(
            data, Transaction, player_map, get_team_data
        )

    def __repr__(self) -> str:
        return f"Player({self.name})"

    def _stat_id_pretty(self, id: str, scoring_period: Any) -> str:
        id_type = STAT_ID_MAP.get(id[:2])
        return f"{id[2:]}_{id_type}" if id_type else str(scoring_period)

    @cached_property
    def nine_cat_averages(self) -> Dict[str, float]:
        return {
            k: round(v, (3 if k in {"FG%", "FT%"} else 1))
            # avg is None when ESPN sends season totals without averages
            for k, v in (
                self.stats.get(f"{self.year}_total", {}).get("avg") or {}
            ).items()
            if k in NINE_CAT_STATS
        }
