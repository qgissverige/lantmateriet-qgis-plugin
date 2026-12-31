# Testing the plugin

Tests are written in 2 separate folders:

- `tests/unit`: testing code which is independent of QGIS API
- `tests/qgis`: testing code which depends on QGIS API

## Requirements

- 3.38 <= QGIS < 3.99

```bash
uv sync --group dev
```

The CI runs the QGIS tests against QGIS 3.44 (LTR) and 4.4 in the official `qgis/qgis` containers.

## Run unit tests

```bash
# run all tests (QGIS tests are skipped if the QGIS python bindings are not importable)
uv run pytest

# run only unit tests
uv run pytest tests/unit

# run only QGIS tests (use a python environment with PyQGIS, e.g. the OSGeo4W/QGIS python or
# a venv created with --system-site-packages)
uv run pytest tests/qgis

# run a specific test function
uv run pytest tests/unit/test_plg_metadata.py::test_metadata_values
```
