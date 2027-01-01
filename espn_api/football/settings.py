from typing import Any, Dict, List

from ..base_settings import BaseSettings
from .constant import SETTINGS_SCORING_FORMAT_MAP, POSITION_MAP, ROSTER_POSITION_MAP


class Settings(BaseSettings):
    def __init__(self, data: Dict[str, Any]) -> None:
        super().__init__(data)
        self.scoring_format: List[Dict[str, Any]] = []
        scoring_items = data["scoringSettings"].get("scoringItems", [])
        lineup_slot_counts = data["rosterSettings"].get("lineupSlotCounts", {})
        self.position_slot_counts: Dict[str, int] = {
            POSITION_MAP[int(slot_id)]: count
            for slot_id, count in lineup_slot_counts.items()
            if int(slot_id) in POSITION_MAP
        }
        roster_position_limits = data["rosterSettings"].get("positionLimits", {})
        # Look up each limit by its position ID rather than by order, since
        # ESPN does not always return every ID or return them in order.
        self.roster_position_limits: Dict[str, int] = {
            ROSTER_POSITION_MAP[int(position_id)]: limit
            for position_id, limit in roster_position_limits.items()
            if ROSTER_POSITION_MAP.get(int(position_id))
        }

        for scoring_item in scoring_items:
            stat_id = scoring_item["statId"]
            points_override = scoring_item.get("pointsOverrides", {}).get("16")

            scoring_type = SETTINGS_SCORING_FORMAT_MAP.get(
                stat_id, {"abbr": "Unknown", "label": "Unknown"}
            )
            scoring_type["id"] = stat_id
            scoring_type["points"] = points_override or scoring_item.get("points", 0)
            self.scoring_format.append(scoring_type)
