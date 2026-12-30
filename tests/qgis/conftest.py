import pytest

pytest.importorskip("qgis.core", reason="QGIS python bindings not available")

from qgis.core import QgsApplication  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def qgis_app():
    app = QgsApplication([], False)
    app.initQgis()
    yield app
    app.exitQgis()
