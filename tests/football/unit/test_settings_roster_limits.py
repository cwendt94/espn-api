from unittest import TestCase

from espn_api.football.settings import Settings


def _make_settings_data(position_limits):
    return {
        "name": "Test League",
        "size": 10,
        "scoringSettings": {
            "scoringType": "H2H_POINTS",
            "scoringEnhancementType": "NONE",
            "matchupTieRule": "NONE",
            "playoffMatchupTieRule": "NONE",
            "scoringItems": [],
        },
        "scheduleSettings": {
            "matchupPeriodCount": 14,
            "matchupPeriods": {},
            "playoffTeamCount": 4,
            "playoffMatchupPeriodLength": 1,
            "playoffSeedingRule": "TOTAL_POINTS_SCORED",
            "divisions": [],
        },
        "tradeSettings": {"vetoVotesRequired": 4, "revisionHours": 48},
        "draftSettings": {"keeperCount": 0},
        "acquisitionSettings": {
            "isUsingAcquisitionBudget": True,
            "acquisitionBudget": 100,
            "acquisitionLimit": 50,
            "matchupAcquisitionLimit": 5,
            "matchupLimitPerScoringPeriod": True,
            "minimumBid": 1,
            "waiverProcessDays": ["MONDAY", "THURSDAY"],
            "waiverProcessHour": 3,
        },
        "rosterSettings": {"lineupSlotCounts": {}, "positionLimits": position_limits},
    }


class TestFootballRosterPositionLimits(TestCase):
    FULL_LIMITS = {
        "0": 0, "1": 4, "2": 8, "3": 8, "4": 3, "5": 3, "6": 0, "7": 0, "8": 0,
        "9": 0, "10": 0, "11": 0, "12": 0, "13": 0, "14": 0, "15": 0, "16": 3,
        "17": -1,
    }

    def test_full_payload(self):
        limits = Settings(_make_settings_data(self.FULL_LIMITS)).roster_position_limits
        self.assertEqual(limits["QB"], 4)
        self.assertEqual(limits["RB"], 8)
        self.assertEqual(limits["TE"], 3)
        self.assertEqual(limits["K"], 3)
        self.assertEqual(limits["D/ST"], 3)
        self.assertNotIn("", limits)

    def test_missing_position_id_does_not_shift_limits(self):
        data = dict(self.FULL_LIMITS)
        del data["3"]  # WR missing
        limits = Settings(_make_settings_data(data)).roster_position_limits
        self.assertNotIn("WR", limits)
        self.assertEqual(limits["TE"], 3)
        self.assertEqual(limits["K"], 3)
        self.assertEqual(limits["D/ST"], 3)

    def test_out_of_order_position_ids(self):
        data = {"16": 2, "1": 1, "5": 1, "2": 5}
        limits = Settings(_make_settings_data(data)).roster_position_limits
        self.assertEqual(limits, {"D/ST": 2, "QB": 1, "K": 1, "RB": 5})

    def test_unknown_position_id_is_skipped(self):
        limits = Settings(_make_settings_data({"1": 2, "99": 7})).roster_position_limits
        self.assertEqual(limits, {"QB": 2})

    def test_missing_position_limits(self):
        data = _make_settings_data({})
        del data["rosterSettings"]["positionLimits"]
        self.assertEqual(Settings(data).roster_position_limits, {})
