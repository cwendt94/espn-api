import datetime
import time
import json
import math
from typing import Any, Callable, Dict, List, Optional, Set, Tuple, Type, Union

from ..base_league import BaseLeague
from ..base_settings import BaseSettings
from .team import Team
from .player import Player
from .matchup import Matchup
from .box_score import BoxScore, H2HCategoryBoxScore, H2HPointsBoxScore, RotoBoxScore
from .activity import Activity
from .constant import POSITION_MAP, ACTIVITY_MAP, TRANSACTION_TYPES
from .settings import Settings
from .transaction import Transaction


class League(BaseLeague):
    """Creates a League instance for Public/Private ESPN league"""

    ScoreTypes: Dict[str, Callable[..., BoxScore]] = {
        "H2H_CATEGORY": H2HCategoryBoxScore,
        "H2H_MOST_CATEGORIES": H2HCategoryBoxScore,
        "H2H_POINTS": H2HPointsBoxScore,
        "ROTO": RotoBoxScore,
    }

    def __init__(
        self,
        league_id: int,
        year: int,
        espn_s2: Optional[str] = None,
        swid: Optional[str] = None,
        fetch_league: bool = True,
        debug: bool = False,
    ) -> None:
        super().__init__(
            league_id=league_id,
            year=year,
            sport="mlb",
            espn_s2=espn_s2,
            swid=swid,
            debug=debug,
        )

        self._set_scoring_class: Callable[[Any], Callable[..., BoxScore]] = (
            lambda scoring_type: League.ScoreTypes.get(scoring_type, H2HPointsBoxScore)
        )

        self.scoring_type: Optional[str] = None
        # One of the ScoreTypes classes, picked from the league's scoring type
        self._box_score_class: Any = None

        if fetch_league:
            self.fetch_league()
        if self._box_score_class is None:
            self._box_score_class = self._set_scoring_class(self.scoring_type)

    def fetch_league(self) -> None:
        data = self._fetch_league()
        self.scoring_type = data["settings"]["scoringSettings"]["scoringType"]
        self._fetch_teams(data)
        self._box_score_class = self._set_scoring_class(self.scoring_type)
        super()._fetch_draft()

    def _fetch_league(
        self, SettingsClass: Type[BaseSettings] = Settings
    ) -> Dict[str, Any]:
        data = super()._fetch_league(SettingsClass=SettingsClass)
        self._fetch_players()
        return data

    # Always builds this sport's Team class, so it takes only the league data,
    # unlike BaseLeague's.
    def _fetch_teams(self, data: Dict[str, Any]) -> None:  # type: ignore[override]
        """Fetch teams in league"""
        super()._fetch_teams(data, TeamClass=Team)

        # replace opponentIds in schedule with team instances
        for team in self.teams:
            team.division_name = self.settings.division_map.get(team.division_id, "")
            for week, matchup in enumerate(team.schedule):
                for opponent in self.teams:
                    if matchup.away_team == opponent.team_id:
                        matchup.away_team = opponent
                    if matchup.home_team == opponent.team_id:
                        matchup.home_team = opponent

    def standings(self) -> List[Team]:
        standings = sorted(
            self.teams,
            key=lambda x: x.final_standing if x.final_standing != 0 else x.standing,
            reverse=False,
        )
        return standings

    def scoreboard(self, matchupPeriod: Optional[int] = None) -> List[Matchup]:
        """Returns list of matchups for a given matchup period"""
        if not matchupPeriod:
            matchupPeriod = self.currentMatchupPeriod

        params = {
            "view": "mMatchup",
        }
        data = self.espn_request.league_get(params=params)
        schedule = data["schedule"]
        matchups = [
            Matchup(matchup)
            for matchup in schedule
            if matchup["matchupPeriodId"] == matchupPeriod
        ]

        for team in self.teams:
            for matchup in matchups:
                if matchup.home_team == team.team_id:
                    matchup.home_team = team
                elif matchup.away_team == team.team_id:
                    matchup.away_team = team

        return matchups

    def transactions(
        self,
        types: Optional[Set[str]] = None,
        scoring_period: Optional[int] = None,
        fill_trade_items: bool = False,
        player_ids: Optional[List[int]] = None,
        fill_from: str = "week",
    ) -> List[Transaction]:
        """Returns a list of transactions for a given scoring period.

        TRADE_ACCEPT rows from mTransactions2 often have empty items except for
        the authenticated owner's deals. Pass fill_trade_items=True to copy
        those legs from player cards. fill_from selects which ids to card:
        'week' (default), 'roster', or 'pool'. player_ids overrides fill_from.
        """
        if types is None:
            types = TRANSACTION_TYPES
        for t in types:
            if t not in TRANSACTION_TYPES:
                raise ValueError(
                    f"Invalid transaction type: {t}. Valid types: {TRANSACTION_TYPES}"
                )

        if scoring_period is None:
            scoring_period = self.scoringPeriodId

        params = {
            "view": "mTransactions2",
            "scoringPeriodId": scoring_period,
        }
        filters = {"transactions": {"filterType": {"value": list(types)}}}
        headers = {"x-fantasy-filter": json.dumps(filters)}
        data = self.espn_request.league_get(params=params, headers=headers)
        transactions = [
            Transaction(t, self.player_map, self.get_team_data)
            for t in data.get("transactions", [])
        ]
        self._fill_trade_accept_from_player_cards(
            transactions,
            scoring_period,
            types,
            fill_trade_items,
            player_ids,
            fill_from,
            Player,
        )
        return transactions

    def recent_activity(
        self, size: int = 25, msg_type: Optional[str] = None, offset: int = 0
    ) -> List[Activity]:
        """Returns a list of recent league activities (Add, Drop, Trade)"""
        if self.year < 2019:
            raise Exception("Cant use recent activity before 2019")

        msg_types: List[Union[int, str]] = [178, 180, 179, 239, 181, 244]
        if msg_type in ACTIVITY_MAP:
            msg_types = [ACTIVITY_MAP[msg_type]]
        params = {"view": "kona_league_communication"}

        filters = {
            "topics": {
                "filterType": {"value": ["ACTIVITY_TRANSACTIONS"]},
                "limit": size,
                "limitPerMessageSet": {"value": 25},
                "offset": offset,
                "sortMessageDate": {"sortPriority": 1, "sortAsc": False},
                "sortFor": {"sortPriority": 2, "sortAsc": False},
                "filterIncludeMessageTypeIds": {"value": msg_types},
            }
        }
        headers = {"x-fantasy-filter": json.dumps(filters)}
        data = self.espn_request.league_get(
            extend="/communication/", params=params, headers=headers
        )
        data = data["topics"]
        activity = [
            Activity(topic, self.player_map, self.get_team_data) for topic in data
        ]

        return activity

    def free_agents(
        self,
        week: Optional[int] = None,
        size: int = 50,
        position: Optional[str] = None,
        position_id: Optional[int] = None,
    ) -> List[Player]:
        """Returns a List of Free Agents for a Given Week\n
        Should only be used with most recent season"""

        if self.year < 2019:
            raise Exception("Cant use free agents before 2019")
        if not week:
            week = self.current_week

        slot_filter = []
        if position and position in POSITION_MAP:
            slot_filter = [POSITION_MAP[position]]
        if position_id:
            slot_filter.append(position_id)

        params = {
            "view": "kona_player_info",
            "scoringPeriodId": week,
        }
        filters = {
            "players": {
                "filterStatus": {"value": ["FREEAGENT", "WAIVERS"]},
                "filterSlotIds": {"value": slot_filter},
                "limit": size,
                "sortPercOwned": {"sortPriority": 1, "sortAsc": False},
                "sortDraftRanks": {
                    "sortPriority": 100,
                    "sortAsc": True,
                    "value": "STANDARD",
                },
            }
        }
        headers = {"x-fantasy-filter": json.dumps(filters)}

        data = self.espn_request.league_get(params=params, headers=headers)
        players = data["players"]

        return [Player(player, self.year) for player in players]

    def box_scores(
        self, matchup_period: Optional[int] = None, scoring_period: Optional[int] = None
    ) -> List[BoxScore]:
        """Returns list of box score for a given matchup or scoring period.

        The concrete type depends on the league's scoring_type:
        - H2H_CATEGORY → H2HCategoryBoxScore (home/away with category results)
        - H2H_MOST_CATEGORIES → H2HCategoryBoxScore
        - H2H_POINTS   → H2HPointsBoxScore   (home/away with point totals)
        - ROTO         → RotoBoxScore        (no home/away — callers iterate
                                              the .teams list instead)
        - any other type (e.g. TOTAL_SEASON_POINTS) → H2HPointsBoxScore
        All of them inherit from BoxScore.
        """
        if self.year < 2019:
            raise Exception("Cant use box score before 2019")

        matchup_id = self.currentMatchupPeriod
        scoring_id = self.current_week
        if matchup_period and scoring_period:
            matchup_id = matchup_period
            scoring_id = scoring_period
        elif matchup_period and matchup_period < matchup_id:
            matchup_id = matchup_period

        params = {
            "view": ["mMatchupScore", "mScoreboard"],
            "scoringPeriodId": scoring_id,
        }

        filters = {"schedule": {"filterMatchupPeriodIds": {"value": [matchup_id]}}}
        headers = {"x-fantasy-filter": json.dumps(filters)}
        data = self.espn_request.league_get(params=params, headers=headers)
        pro_schedule = self._get_pro_schedule(scoring_id)

        schedule = data["schedule"]
        box_data = [
            self._box_score_class(matchup, pro_schedule, self.year, scoring_id)
            for matchup in schedule
        ]

        team_map = {t.team_id: t for t in self.teams}
        for matchup in box_data:
            if self.scoring_type == "ROTO":
                for entry in matchup.teams:
                    entry["team"] = team_map.get(entry["team"], entry["team"])
            else:
                if matchup.home_team in team_map:
                    matchup.home_team = team_map[matchup.home_team]
                if matchup.away_team in team_map:
                    matchup.away_team = team_map[matchup.away_team]
        return box_data

    def player_info(
        self, name: Optional[str] = None, playerId: Optional[Union[int, list]] = None
    ) -> Optional[Union[Player, List[Player]]]:
        """Returns Player class if name or playerId found"""
        if name and name in self.player_map:
            playerId = self.player_map[name]
        if playerId is None:
            return None
        if not isinstance(playerId, list):
            playerId = [playerId]

        split_filters = ["0{}{}".format(i, self.year) for i in range(1, 4)]
        data = self.espn_request.get_player_card(
            playerId, self.finalScoringPeriod, additional_filters=split_filters
        )
        if len(data["players"]) == 1:
            return Player(
                data["players"][0],
                self.year,
                player_map=self.player_map,
                get_team_data=self.get_team_data,
            )
        if len(data["players"]) > 1:
            return [
                Player(
                    player,
                    self.year,
                    player_map=self.player_map,
                    get_team_data=self.get_team_data,
                )
                for player in data["players"]
            ]
        return None

    def refresh(self) -> None:
        """Gets latest league data without re-fetching all players"""
        data = super()._fetch_league(SettingsClass=Settings)
        self.scoring_type = data["settings"]["scoringSettings"]["scoringType"]
        self._fetch_teams(data)
        self._box_score_class = self._set_scoring_class(self.scoring_type)

    def load_roster_week(self, week: int) -> None:
        """Sets Teams Roster for a Certain Week"""
        params = {"view": "mRoster", "scoringPeriodId": week}
        data = self.espn_request.league_get(params=params)

        team_roster = {}
        for team in data["teams"]:
            team_roster[team["id"]] = team["roster"]

        for team in self.teams:
            roster = team_roster[team.team_id]
            team._fetch_roster(roster, self.year)
