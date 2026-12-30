# Contributing

Pull requests for features and fixes are welcome.

## Set up

espn-api uses [uv](https://docs.astral.sh/uv/) to manage its environment.

```bash
git clone https://github.com/cwendt94/espn-api
cd espn-api
uv sync --extra dev
```

## Tests

```bash
uv run pytest tests --ignore-glob='**/integration/**'
```

Leave out `--ignore-glob` to also run the integration tests, which call ESPN.

## Format and type check

```bash
uv run black espn_api tests
uv run mypy espn_api
```

## Docs

These docs live in the `docs/` folder and are built with [MkDocs](https://www.mkdocs.org/) and the [Material](https://squidfunk.github.io/mkdocs-material/) theme.

```bash
uv sync --extra docs
uv run mkdocs serve
```

Then open <http://127.0.0.1:8000>. The site rebuilds as you edit.

- Sport guides and class tables are hand-written Markdown in `docs/<sport>/`. When you add or change a field or method, update the matching page in the same pull request.
- The [API reference](../reference/index.md) is generated from the code with [mkdocstrings](https://mkdocstrings.github.io/), so docstrings you add show up there automatically.
- Pull requests run `mkdocs build --strict`, which fails on broken links. Merges to `master` publish the site.
