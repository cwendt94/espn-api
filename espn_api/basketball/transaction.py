from typing import Any, Callable, Dict, List, Optional


class Transaction(object):
    def __init__(
        self,
        data: Dict[str, Any],
        player_map: Dict[Any, Any],
        get_team_data: Callable[[Any], Any],
    ) -> None:
        self.id: Optional[str] = data.get("id")
        self.team_id: int = data["teamId"]
        # The league's Team object, or None if the team isn't found
        self.team: Any = get_team_data(self.team_id)
        self.type: str = data["type"]
        self.status: str = data["status"]
        self.scoring_period: int = data["scoringPeriodId"]
        self.date: Optional[int] = (
            data.get("processDate")
            or data.get("acceptedDate")
            or data.get("proposedDate")
        )
        self.bid_amount: Optional[int] = data.get("bidAmount")
        self.related_transaction_id: Optional[str] = data.get("relatedTransactionId")
        self.member_id: Optional[str] = data.get("memberId")
        self.items: List[TransactionItem] = []
        for item in data.get("items") or []:
            self.items.append(TransactionItem(item, player_map))

    def __repr__(self) -> str:
        items = ", ".join([str(item) for item in self.items])
        team_name = self.team.team_name if self.team else f"Team({self.team_id})"
        return f"Transaction({team_name} {self.type} {items})"


class TransactionItem(object):
    def __init__(self, data: Dict[str, Any], player_map: Dict[Any, Any]) -> None:
        self.type: str = data["type"]
        self.playerId: int = data["playerId"]
        self.player: str = player_map.get(data["playerId"], "Unknown")
        self.from_team_id: Optional[int] = data.get("fromTeamId")
        self.to_team_id: Optional[int] = data.get("toTeamId")

    def __repr__(self) -> str:
        return f"{self.type} {self.player}"
