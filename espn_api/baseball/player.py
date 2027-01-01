from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

from .transaction import Transaction
from ..utils.trade_fill import player_transactions
from .constant import (
    DEFAULT_POSITION_MAP,
    POSITION_MAP,
    PRO_TEAM_MAP,
    STATS_MAP,
    STAT_SPLIT_MAP,
    PITCHER_ONLY_STATS,
    BATTER_ONLY_STATS,
    PITCHER_POSITIONS,
    BATTER_POSITIONS,
)
from .utils import json_parsing


class Player(object):
    """Player are part of team"""

    def __init__(
        self,
        data: Dict[str, Any],
        year: int,
        player_map: Optional[Dict[Any, Any]] = None,
        get_team_data: Optional[Callable[[Any], Any]] = None,
    ) -> None:
        self.name: str = json_parsing(data, "fullName")
        self.playerId: int = json_parsing(data, "id")
        self.position: str = DEFAULT_POSITION_MAP.get(
            json_parsing(data, "defaultPositionId"),
            str(json_parsing(data, "defaultPositionId")),
        )
        self.lineupSlot: str = POSITION_MAP.get(data.get("lineupSlotId"), "")
        # Position names, or the slot id number for slots not in POSITION_MAP
        self.eligibleSlots: List[Any] = [
            POSITION_MAP.get(pos, pos) for pos in json_parsing(data, "eligibleSlots")
        ]  # if position isn't in position map, just use the position id number
        self.acquisitionType: str = json_parsing(data, "acquisitionType")
        raw_acq_date = json_parsing(data, "acquisitionDate")
        self.acquisitionDate: Optional[datetime] = (
            datetime.fromtimestamp(raw_acq_date / 1000) if raw_acq_date else None
        )  # ESPN timestamps are milliseconds
        # Team abbreviation, or the pro team id when it isn't in PRO_TEAM_MAP
        self.proTeam: Any = PRO_TEAM_MAP.get(
            json_parsing(data, "proTeamId"), json_parsing(data, "proTeamId")
        )
        self.injuryStatus: str = json_parsing(data, "injuryStatus")
        self.status: str = json_parsing(data, "status")
        # Season (0) and per-scoring-period stats
        self.stats: Dict[Any, Dict[str, Any]] = {}

        # pool entry fields exist either nested under 'playerPoolEntry' (roster/free agent)
        # or at the top level (player_info card response)
        pool_entry = data["playerPoolEntry"] if "playerPoolEntry" in data else data
        self.on_team_id: Optional[int] = pool_entry.get("onTeamId")
        self.keeper_value: Optional[int] = pool_entry.get("keeperValue")
        self.keeper_value_future: Optional[int] = pool_entry.get("keeperValueFuture")
        self.lineup_locked: bool = pool_entry.get("lineupLocked", False)
        self.roster_locked: bool = pool_entry.get("rosterLocked", False)
        self.trade_locked: bool = pool_entry.get("tradeLocked", False)

        player = pool_entry.get("player") or data.get("player", {})
        self.injuryStatus = player.get("injuryStatus", self.injuryStatus)
        self.injured: bool = player.get("injured", False)
        self.first_name: str = player.get("firstName", "")
        self.last_name: str = player.get("lastName", "")
        self.active: bool = player.get("active", True)
        self.droppable: bool = player.get("droppable", True)
        self.jersey: Optional[str] = player.get("jersey")
        self.laterality: Optional[str] = player.get("laterality")
        self.stance: Optional[str] = player.get("stance")
        raw_news_date = player.get("lastNewsDate")
        self.last_news_date: Optional[datetime] = (
            datetime.fromtimestamp(raw_news_date / 1000) if raw_news_date else None
        )  # ESPN timestamps are milliseconds
        self.season_outlook: str = player.get("seasonOutlook", "")

        ownership = player.get("ownership", {})
        self.percent_owned: float = round(ownership.get("percentOwned", -1), 2)
        self.percent_started: float = round(ownership.get("percentStarted", -1), 2)
        self.percent_owned_change: Optional[float] = ownership.get("percentChange")
        self.adp: Optional[float] = ownership.get("averageDraftPosition")
        self.adp_change: Optional[float] = ownership.get(
            "averageDraftPositionPercentChange"
        )
        self.auction_value: Optional[float] = ownership.get("auctionValueAverage")
        self.auction_value_change: Optional[float] = ownership.get(
            "auctionValueAverageChange"
        )

        self.draft_ranks: Dict[str, Dict[str, Any]] = {
            rank_type: {
                "rank": rank_data["rank"],
                "auction_value": rank_data["auctionValue"],
            }
            for rank_type, rank_data in player.get("draftRanksByRankType", {}).items()
        }

        # filter stats based on player eligibility: exclude pitcher-only stats if not eligible for pitcher slots,
        # and exclude batter-only stats if not eligible for batter slots (handles multi-position players like Ohtani)
        eligible_set = set(self.eligibleSlots)
        is_eligible_pitcher = bool(PITCHER_POSITIONS & eligible_set)
        is_eligible_batter = bool(BATTER_POSITIONS & eligible_set)

        # add available stats
        # Stats by split name (for example "season" or "last_7"), then by
        # scoring period
        self.stats_splits: Dict[str, Dict[Any, Dict[str, Any]]] = {
            label: {} for label in STAT_SPLIT_MAP.values()
        }
        player_stats = player.get("stats", [])
        for stats in player_stats:
            stats_split_type = stats.get("statSplitTypeId")
            if stats.get("seasonId") != year:
                continue
            if stats_split_type not in STAT_SPLIT_MAP:
                continue  # intentionally skip split types not in STAT_SPLIT_MAP (e.g. projected season)
            stats_breakdown = stats.get("stats") or stats.get("appliedStats", {})
            filtered_breakdown: Dict[str, Any] = {}
            for k, v in stats_breakdown.items():
                stat_id = int(k)
                if not is_eligible_pitcher and stat_id in PITCHER_ONLY_STATS:
                    continue  # skip pitcher-only stats if not eligible for pitcher positions
                if not is_eligible_batter and stat_id in BATTER_ONLY_STATS:
                    continue  # skip batter-only stats if not eligible for batter positions
                filtered_breakdown[k] = v
            breakdown = {
                STATS_MAP.get(int(k), k): v for (k, v) in filtered_breakdown.items()
            }
            points = round(stats.get("appliedTotal", 0), 2)
            scoring_period = stats.get("scoringPeriodId")
            stat_source = stats.get("statSourceId")
            points_type, breakdown_type = (
                ("points", "breakdown")
                if stat_source == 0
                else ("projected_points", "projected_breakdown")
            )
            # populate stats_splits for all split types
            split_label = STAT_SPLIT_MAP[stats_split_type]
            split_bucket = self.stats_splits[split_label]
            if scoring_period in split_bucket:
                split_bucket[scoring_period][points_type] = points
                split_bucket[scoring_period][breakdown_type] = breakdown
            else:
                split_bucket[scoring_period] = {
                    points_type: points,
                    breakdown_type: breakdown,
                }
            # keep self.stats backwards-compatible: mirror season (0) and box_score (5)
            # splits into the legacy flat dict that existed before stats_splits
            if stats_split_type in (0, 5):
                if scoring_period in self.stats:
                    self.stats[scoring_period][points_type] = points
                    self.stats[scoring_period][breakdown_type] = breakdown
                else:
                    self.stats[scoring_period] = {
                        points_type: points,
                        breakdown_type: breakdown,
                    }

        self.total_points: float = self.stats.get(0, {}).get("points", 0)
        self.projected_total_points: float = self.stats.get(0, {}).get(
            "projected_points", 0
        )
        self.transactions: List[Transaction] = player_transactions(
            data, Transaction, player_map, get_team_data
        )

    def __repr__(self) -> str:
        return "Player(%s)" % (self.name,)
