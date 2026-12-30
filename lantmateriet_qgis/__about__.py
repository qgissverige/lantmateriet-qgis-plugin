"""Plugin metadata read from metadata.txt (version and changelog are injected at build)."""

from configparser import ConfigParser
from pathlib import Path

DIR_PLUGIN_ROOT: Path = Path(__file__).parent
PLG_METADATA_FILE: Path = DIR_PLUGIN_ROOT / "metadata.txt"

_config = ConfigParser()
_config.read(PLG_METADATA_FILE, encoding="UTF-8")
_general = _config["general"]

__title__: str = _general["name"]
__version__: str = _general["version"]
__uri_homepage__: str = _general["homepage"]
__icon_path__: Path = DIR_PLUGIN_ROOT / _general["icon"]
