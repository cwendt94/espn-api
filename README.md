![](https://github.com/cwendt94/espn-api/workflows/Espn%20API/badge.svg)
![](https://github.com/cwendt94/espn-api/workflows/Espn%20API%20Integration%20Test/badge.svg) [![codecov](https://codecov.io/gh/cwendt94/espn-api/branch/master/graphs/badge.svg)](https://codecov.io/gh/cwendt94/espn-api) [![Join the chat at https://gitter.im/ff-espn-api/community](https://badges.gitter.im/ff-espn-api/community.svg)](https://gitter.im/ff-espn-api/community?utm_source=badge&utm_medium=badge&utm_campaign=pr-badge&utm_content=badge) [![PyPI version](https://badge.fury.io/py/espn-api.svg)](https://badge.fury.io/py/espn-api)<a target="_blank" href="https://www.python.org/downloads/" title="Python version"><img src="https://img.shields.io/badge/python-%3E=_3.10-teal.svg"></a> [![Docs](https://img.shields.io/badge/docs-cwendt94.github.io%2Fespn--api-2563eb)](https://cwendt94.github.io/espn-api/)


## ESPN API
**[Read the docs](https://cwendt94.github.io/espn-api/)** for guides, examples and the full API reference.

This package uses ESPN's Fantasy API to extract data from any public or private league for **Fantasy Football, Basketball, Baseball, Hockey and WNBA**.  
Please feel free to make suggestions, bug reports, and pull request for features or fixes!

This package was inspired and based off of [rbarton65/espnff](https://github.com/rbarton65/espnff).


## Installing
### Note
For contributors, please refer to the development section.

Latest release with pip:
```
pip install espn_api
```

Clone from source with Git and [uv](https://docs.astral.sh/uv/):
```
git clone https://github.com/cwendt94/espn-api
cd espn-api
uv sync
```


## Development
This project's development tooling uses [uv](https://docs.astral.sh/uv/) as the dependency/environment manager, in order to create an easy, reproducible development workflow. With uv installed, run `uv sync --extra dev` at the root of your clone to setup the dev environment. The formatter needs Python 3.10+.
### Tests
```
uv run pytest tests --ignore-glob='**/integration/**'
```
Omit the `--ignore-glob` option to run all tests(including those that hit live ESPN).
### Format
```
uv run black espn_api tests
```

### Type check
```
uv run mypy espn_api
```

### Docs
The docs site lives in `docs/` and is built with [MkDocs](https://www.mkdocs.org/). To preview it locally:
```
uv sync --extra docs
uv run mkdocs serve
```
Changes merged to master are published to https://cwendt94.github.io/espn-api/ automatically.


## Usage
See the [docs](https://cwendt94.github.io/espn-api/) for getting started guides, private league setup and the full API reference.
```python
# Football API
from espn_api.football import League
# Basketball API
from espn_api.basketball import League
# Hockey API
from espn_api.hockey import League
# Baseball API
from espn_api.baseball import League
# WNBA API
from espn_api.wbasketball import League
# Init
league = League(league_id=222, year=2019)
```


## [Discussions](https://github.com/cwendt94/espn-api/discussions) (new)
If you have any questions about the package, ESPN API data, or want to talk about a feature please start a [discussion](https://github.com/cwendt94/espn-api/discussions)! 


## Issue Reporting
If you find a bug follow the steps below for reporting.

1. Open a [new issue](https://github.com/cwendt94/espn-api/issues) with a brief description of the bug for the title. In the title also add which sport (Football or Basketball)

2. Run the application in debug mode to view ESPN API request's and response's
    ```python
    # ... import statement above
    league = League(league_id=1245, year=2019, debug=True)
    ```
    The application will print all requests and the response from ESPN's API in the console. I would suggest piping the console output to a text file as it will be a lot of data.

3. Find the last log before the crash and copy it in the issue descrption with the line number of the crash or possible bug.

4. Submit the new issue!

I will try to comment on the issue as soon as possible with my thoughts and possible fix!
