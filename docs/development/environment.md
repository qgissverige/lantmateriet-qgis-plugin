# Development

## Environment setup

Install [uv](https://docs.astral.sh/uv/), then create the environment and install the git hooks:

```bash
# install the plugin, development tools (qgis-plugin-dev-tools, pytest, ...) and documentation tools
uv sync --group dev --group docs

# install git hooks (pre-commit); the hooks use tools from the project environment
uv run pre-commit install
```

Translations need PyQt5's `pylupdate5` (installed with the `dev` group) and Qt's `lrelease` (see [translation](translation.md)).

## Running QGIS with the plugin

[qgis-plugin-dev-tools](https://github.com/nlsfi/qgis-plugin-dev-tools) (`qpdt`) starts QGIS with the plugin from the working directory installed and enabled.

1. Copy `.env.example` to `.env` and set `QGIS_EXECUTABLE_PATH` to your QGIS executable (and optionally a development profile).
2. Start QGIS:

    ```bash
    uv run qpdt start
    ```

Install the [Plugin Reloader](https://plugins.qgis.org/plugins/plugin_reloader) plugin in the development profile to reload code changes without restarting QGIS.
