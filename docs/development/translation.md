# Manage translations

## Requirements

Translations are managed with `qpdt` (qgis-plugin-dev-tools), configured in `pyproject.toml`. It needs PyQt5's `pylupdate5` (installed with the `dev` group; on Windows `PyQt5.pylupdate_main` is used) and Qt's `lrelease` for compiling. Typically on Ubuntu:

```bash
sudo apt install qttools5-dev-tools
```

On Windows `lrelease` is usually not shipped with QGIS; compile the `.ts` files with Qt Linguist (`linguist.exe`) instead.

## Workflow

1. Update `.ts` files (also done by the `update-translations` pre-commit hook):

    ```bash
    uv run qpdt transup
    ```

2. Translate your text using Qt Linguist or directly in the `.ts` files in `lantmateriet_qgis/resources/i18n`.
3. Compile them:

    ```bash
    uv run qpdt transcompile
    ```

Compiled `.qm` files are not committed; they are created in the release build.
