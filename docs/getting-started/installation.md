# Installation

espn-api needs **Python 3.10 or newer**.

=== "pip"

    ```bash
    pip install espn_api
    ```

=== "uv"

    ```bash
    uv add espn_api
    ```

=== "From source"

    ```bash
    git clone https://github.com/cwendt94/espn-api
    cd espn-api
    uv sync
    ```

The only runtime dependency is [`requests`](https://requests.readthedocs.io/) (with `urllib3` and `idna`).

## Check the install

```python
>>> import espn_api
>>> from espn_api.football import League
```

## Imports for each sport

Each sport has its own package with its own `League` class:

```python
from espn_api.football import League     # NFL
from espn_api.basketball import League   # NBA
from espn_api.wbasketball import League  # WNBA
from espn_api.baseball import League     # MLB
from espn_api.hockey import League       # NHL
```

Next, follow the [Quickstart](quickstart.md).
