# Private leagues

Private leagues need two cookies from your ESPN login: `espn_s2` and `SWID`. espn-api sends them with every request.

```python
from espn_api.football import League

league = League(
    league_id=123456,
    year=2026,
    espn_s2="AEB...long string...",
    swid="{ABCD1234-5678-90EF-ABCD-1234567890AB}",
)
```

## Finding your cookies

1. Log in to [fantasy.espn.com](https://fantasy.espn.com) in a desktop browser.
2. Open the browser's developer tools and find the cookies for `espn.com`:
    - **Chrome / Edge:** Application tab > Storage > Cookies > `https://fantasy.espn.com`
    - **Firefox:** Storage tab > Cookies > `https://fantasy.espn.com`
    - **Safari:** Storage tab > Cookies (turn on the Develop menu in Settings > Advanced first)
3. Copy the values of `espn_s2` and `SWID`. Keep the curly braces in `SWID`.

The community has more tips in [this discussion](https://github.com/cwendt94/espn-api/discussions/150).

!!! warning "Keep your cookies secret"
    These cookies act like your ESPN password. Don't commit them to a repository; read them from environment variables instead:

    ```python
    import os

    league = League(
        league_id=123456,
        year=2026,
        espn_s2=os.environ["ESPN_S2"],
        swid=os.environ["ESPN_SWID"],
    )
    ```

## When something goes wrong

| Exception | Meaning |
| --- | --- |
| `ESPNAccessDenied("espn_s2 and swid are required")` | The league is private and no cookies were passed. |
| `ESPNAccessDenied("League ... cannot be accessed with the provided credentials")` | Cookies were passed but ESPN rejected them. They may have expired; log in again and copy fresh values. |
| `ESPNInvalidLeague` | ESPN says the league doesn't exist for that year. Check the ID and the season. |
| `ESPNUnknownError` | ESPN returned another HTTP error. |

All three live in `espn_api.requests.espn_requests`:

```python
from espn_api.requests.espn_requests import ESPNAccessDenied, ESPNInvalidLeague
```
