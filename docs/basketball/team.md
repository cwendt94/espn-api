# Documentation of all variables for Team Class

## Variables
Check out [Player Class](player.md)!
```python3
team_id: int
team_abbrev: str
team_name: str
division_id: str
division_name: str
wins: int
losses: int
ties: int
points_for: int # total points for through out the season
points_against: int # total points against through out the season
owners: List[str] # array of owner ids
standing: int # standing before playoffs
final_standing: int # final standing at end of season
logo_url: str
roster: List[Player]
schedule: List[Matchup]
