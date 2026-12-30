from packaging.version import parse

from lantmateriet_qgis import __about__


def test_metadata_file_exists():
    assert __about__.PLG_METADATA_FILE.is_file()
    assert __about__.__icon_path__.is_file()


def test_metadata_values():
    assert __about__.__title__
    assert __about__.__uri_homepage__.startswith("https://")
    assert parse(__about__.__version__)
