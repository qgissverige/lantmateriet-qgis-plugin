# Packaging and deployment

## Packaging

This plugin is packaged with [qgis-plugin-dev-tools](https://github.com/nlsfi/qgis-plugin-dev-tools) (`qpdt`), configured in the `[tool.qgis_plugin_dev_tools]` section of `pyproject.toml`.

The build copies the plugin package as it is in the working directory, adds `LICENSE`, and inserts the version number and changelog notes from `CHANGELOG.md` into `metadata.txt`. The zip is written to `dist/`.

```bash
# compile translations first (see translation docs)
uv run qpdt transcompile
# build dist/lantmateriet_qgis-<version>.zip
uv run qpdt build
# build with another version number
uv run qpdt build --version 1.3.1-rc1
```

Before releasing, the build is also checked in CI. You can do the same locally:

```bash
mkdir build_scan && python -m zipfile -e dist/*.zip build_scan/
# only high severity issues, matching the QGIS plugin repository policy
uv run bandit -r build_scan/ -lll
```

The CI additionally imports the plugin from the unzipped build inside a QGIS container as a smoke test.

## Release a version

Through git workflow:

1. Add the new version heading to the top of `CHANGELOG.md`, in the format `## X.Y.Z - date`
2. Apply a git tag with the relevant version: `git tag -a X.y.z {git commit hash} -m "This version rocks!"`
3. Push the tag: `git push origin X.y.z`

The `Build & Release` workflow then builds, scans and smoke tests the plugin, creates a GitHub release with the zip, and publishes it to the QGIS plugin repository. Version and changelog in `metadata.txt` are filled in automatically, so do not edit them by hand.

Publishing uses the `OSGEO_USER` and `OSGEO_PASSWORD` repository secrets, passed to `qpdt publish` as `QPDT_PUBLISH_USERNAME` and `QPDT_PUBLISH_PASSWORD`.
