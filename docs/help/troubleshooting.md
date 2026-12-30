# Troubleshooting

## Common errors

??? failure "`ESPNAccessDenied: espn_s2 and swid are required`"
    The league is private. Pass your `espn_s2` and `swid` cookies. See [Private leagues](../getting-started/private-leagues.md).

??? failure "`ESPNAccessDenied: League ... cannot be accessed with the provided credentials`"
    ESPN rejected the cookies you passed. They may have expired, or the account isn't in that league. Log in again and copy fresh values.

??? failure "`ESPNInvalidLeague: League ... does not exist`"
    Check the league ID and the `year`. Basketball and hockey seasons are named after the year they end.

??? failure "`Exception: Cant use box score before 2019`"
    `box_scores()`, `free_agents()` and `recent_activity()` only work for 2019 and later. For older football seasons use `scoreboard()`.

??? failure "`recent_activity()` returns an empty list"
    The activity feed needs a logged-in request. Pass your cookies, even for a public league.

??? question "Player or team data looks out of date"
    The objects on a `League` are a snapshot from when it was loaded. Call `league.refresh()` (football and baseball) or `league.fetch_league()` to reload, or create a new `League`.

## Debug mode

Pass `debug=True` to print every request espn-api makes and the response ESPN sends back:

```python
league = League(league_id=123456, year=2026, debug=True)
```

The output is long, so it's easiest to send it to a file:

```bash
python my_script.py > espn_debug.txt 2>&1
```

## Reporting a bug

1. Search the [open issues](https://github.com/cwendt94/espn-api/issues) to see if it's already known.
2. Open a [new issue](https://github.com/cwendt94/espn-api/issues/new/choose) with a short title that names the sport, for example "Football: box_scores fails in week 1".
3. Run your code with `debug=True` and include the last request and response before the error, plus the line where it failed.

!!! warning
    Remove your `espn_s2` and `SWID` values from anything you paste into an issue.

For questions, ideas or help with ESPN's data, start a thread in [Discussions](https://github.com/cwendt94/espn-api/discussions).
