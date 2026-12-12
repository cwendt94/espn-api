from typing import Any
from unittest import TestCase

from espn_api.football.settings import Settings


def _make_settings_data(lineup_slot_counts: dict[str, int]) -> dict[str, Any]:
    return {
        "scheduleSettings": {
            "matchupPeriodCount": 1,
            "matchupPeriods": [],
            "playoffTeamCount": 0,
            "playoffSeedingRule": "",
        },
        "tradeSettings": {"vetoVotesRequired": 0},
        "size": 1,
        "draftSettings": {"keeperCount": 0},
        "name": "Test",
        "scoringSettings": {
            "matchupTieRule": "",
            "playoffMatchupTieRule": "",
            "scoringItems": [],
        },
        "acquisitionSettings": {"isUsingAcquisitionBudget": False},
        "rosterSettings": {"lineupSlotCounts": lineup_slot_counts},
    }


class SettingsTest(TestCase):
    def test_missing_lineup_slot_preserves_position_counts(self):
        lineup_slot_counts = {
            "0": 1,
            "1": 0,
            "2": 2,
            "3": 0,
            "4": 2,
            "5": 0,
            "6": 1,
            "7": 0,
            "8": 0,
            "9": 0,
            "10": 0,
            "12": 0,
            "13": 0,
            "14": 0,
            "15": 0,
            "16": 1,
            "17": 1,
            "18": 0,
            "19": 0,
            "20": 7,
            "21": 1,
            "22": 0,
            "23": 1,
            "24": 0,
        }

        settings = Settings(_make_settings_data(lineup_slot_counts))

        self.assertEqual(
            settings.position_slot_counts,
            {
                "QB": 1,
                "TQB": 0,
                "RB": 2,
                "RB/WR": 0,
                "WR": 2,
                "WR/TE": 0,
                "TE": 1,
                "OP": 0,
                "DT": 0,
                "DE": 0,
                "LB": 0,
                "CB": 0,
                "S": 0,
                "DB": 0,
                "DP": 0,
                "D/ST": 1,
                "K": 1,
                "P": 0,
                "HC": 0,
                "BE": 7,
                "IR": 1,
                "": 0,
                "RB/WR/TE": 1,
                "ER": 0,
            },
        )

    def test_out_of_order_lineup_slots_map_by_id(self):
        settings = Settings(_make_settings_data({"20": 7, "17": 1, "0": 2, "1": 0}))

        self.assertEqual(
            settings.position_slot_counts,
            {"BE": 7, "K": 1, "QB": 2, "TQB": 0},
        )

    def test_full_slot_mapping_ignores_unknown_ids(self):
        lineup_slot_counts = {"99": 99}
        lineup_slot_counts.update({str(slot_id): slot_id for slot_id in range(26)})

        settings = Settings(_make_settings_data(lineup_slot_counts))

        self.assertEqual(
            settings.position_slot_counts,
            {
                "QB": 0,
                "TQB": 1,
                "RB": 2,
                "RB/WR": 3,
                "WR": 4,
                "WR/TE": 5,
                "TE": 6,
                "OP": 7,
                "DT": 8,
                "DE": 9,
                "LB": 10,
                "DL": 11,
                "CB": 12,
                "S": 13,
                "DB": 14,
                "DP": 15,
                "D/ST": 16,
                "K": 17,
                "P": 18,
                "HC": 19,
                "BE": 20,
                "IR": 21,
                "": 22,
                "RB/WR/TE": 23,
                "ER": 24,
                "Rookie": 25,
            },
        )
