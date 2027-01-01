from typing import Any, Dict


class Record(object):

    def __init__(self, data: Dict[str, Any]) -> None:
        self.games_back: float = data["gamesBack"]
        self.losses: int = data["losses"]
        self.points_against: float = data["pointsAgainst"]
        self.points_for: float = data["pointsFor"]
        self.ties: int = data["ties"]
        self.wins: int = data["wins"]

    def __add__(self, otherRecord: "Record") -> "Record":
        data: Dict[str, Any] = {}
        data["gamesBack"] = self.games_back + otherRecord.games_back
        data["losses"] = self.losses + otherRecord.losses
        data["pointsAgainst"] = self.points_against + otherRecord.points_against
        data["pointsFor"] = self.points_for + otherRecord.points_for
        data["ties"] = self.ties + otherRecord.ties
        data["wins"] = self.wins + otherRecord.wins
        return Record(data)

    def get_standing_str(self) -> str:
        docstring = f"Wins: {self.wins} \nLosses: {self.losses} \nTies: {self.ties}"
        return docstring
