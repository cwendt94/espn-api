---
hide:
  - navigation
  - toc
---

<div class="hero" markdown>

# espn-api

**A Python client for ESPN Fantasy leagues.** Pull teams, rosters, matchups, box scores, free agents, transactions and settings from any public or private league, in a few lines of code.

[Get started :material-arrow-right:](getting-started/quickstart.md){ .md-button .md-button--primary }
[View on GitHub :fontawesome-brands-github:](https://github.com/cwendt94/espn-api){ .md-button }

</div>

```bash
pip install espn_api
```

```python
from espn_api.football import League

league = League(league_id=123456, year=2026)

for team in league.standings():
    print(team.team_name, team.wins, team.losses)
```

## Every ESPN fantasy sport

<div class="grid cards" markdown>

-   :material-football:{ .lg .middle } **Football**

    ---

    Box scores with live and projected points, power rankings, weekly standings with tiebreakers, FAAB offer reports and more.

    [:octicons-arrow-right-24: Football guide](football/index.md)

-   :material-basketball:{ .lg .middle } **Basketball**

    ---

    Points and category leagues, matchup or single-day box scores, nine-category averages and player news.

    [:octicons-arrow-right-24: Basketball guide](basketball/index.md)

-   :material-baseball:{ .lg .middle } **Baseball**

    ---

    Head-to-head points, categories and rotisserie leagues, stat splits, keeper values and transactions.

    [:octicons-arrow-right-24: Baseball guide](baseball/index.md)

-   :material-hockey-sticks:{ .lg .middle } **Hockey**

    ---

    Teams, rosters, scoreboards, box scores, free agents and league activity.

    [:octicons-arrow-right-24: Hockey guide](hockey/index.md)

-   :material-basketball-hoop:{ .lg .middle } **WNBA**

    ---

    Teams, rosters, scoreboards, box scores, free agents and league activity.

    [:octicons-arrow-right-24: WNBA guide](wnba/index.md)

-   :material-code-braces:{ .lg .middle } **API reference**

    ---

    Every class, method and attribute, generated from the source code so it always matches the installed version.

    [:octicons-arrow-right-24: API reference](reference/index.md)

</div>

## Why espn-api

- **One object to start from.** Create a `League` and everything else hangs off it: `league.teams`, `league.settings`, `league.draft`, `league.box_scores()`.
- **Public and private leagues.** Pass your `espn_s2` and `SWID` cookies once and every request is authenticated. See [Private leagues](getting-started/private-leagues.md).
- **Past seasons too.** Pass any `year` to load history. ESPN serves older seasons from a separate endpoint, and espn-api switches to it for you.
- **Plain Python objects.** No pandas or other heavy dependencies; results are lists of regular classes that are easy to turn into whatever you need.

## Community

Questions and ideas are welcome in [GitHub Discussions](https://github.com/cwendt94/espn-api/discussions). Found a bug? See [Troubleshooting](help/troubleshooting.md) for how to report it with debug output.

espn-api was inspired by and originally based on [rbarton65/espnff](https://github.com/rbarton65/espnff).
