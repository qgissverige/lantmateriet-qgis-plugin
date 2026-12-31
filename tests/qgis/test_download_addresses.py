import gc

import pytest
from qgis.core import (
    QgsFeatureSink,
    QgsGeometry,
    QgsProcessingContext,
    QgsVectorLayer,
)

from lantmateriet_qgis.processing.download_addresses import (
    DownloadAddressesBoundingAlgorithm,
    fields,
    to_feature,
)

ADDRESS = {
    "objektidentitet": "c92e4836-117e-406d-8325-ed665de007d8",
    "geometry": QgsGeometry.fromWkt("POINT (132000 6393000)"),
    "adressplatsattribut": {
        "adressplatsbeteckning": {
            "adressplatsnummer": "41",
            "avvikerFranStandarden": False,
        },
        "adressplatstyp": "Gatuadressplats",
        "objektversion": 1,
        "postnummer": 57132,
        "postort": "Nässjö",
    },
    "adressomrade": {"adressomradesnamn": "Storgatan"},
    "registerenhetsreferens": {"registerenhet": "x"},
}


# Due to variations in the support for JSON fields we need to test multiple formats
@pytest.mark.parametrize("extension", ["gpkg", "geojson", "shp"])
def test_features_can_be_written_to_file(tmp_path, extension):
    path = str(tmp_path / f"out.{extension}")
    algorithm = DownloadAddressesBoundingAlgorithm()
    algorithm.initAlgorithm()
    context = QgsProcessingContext()
    sink, dest_id, output_fields = algorithm.load_sink({"OUTPUT": path}, context)

    assert sink.addFeatures(
        [to_feature(ADDRESS, output_fields)], QgsFeatureSink.Flag.FastInsert
    )
    del sink
    gc.collect()  # flushes the writer

    layer = QgsVectorLayer(path, "test", "ogr")
    assert layer.isValid()
    assert layer.featureCount() == 1
    values = [str(v) for v in next(layer.getFeatures()).attributes()]
    assert ADDRESS["objektidentitet"] in values
    assert any("Gatuadressplats" in v for v in values)


def test_features_can_be_written_to_memory_layer():
    layer = QgsVectorLayer("Point?crs=EPSG:3006", "test", "memory")
    layer.dataProvider().addAttributes(list(fields))
    layer.updateFields()

    feature = to_feature(ADDRESS)
    ok, added = layer.dataProvider().addFeatures([feature])

    assert ok
    assert len(added) == 1
    assert layer.featureCount() == 1
    stored = next(layer.getFeatures())
    assert stored["adressplatsattribut"]["adressplatstyp"] == "Gatuadressplats"
