from qgis.core import QgsApplication, QgsExpression

from lantmateriet_qgis.processing import LantmaterietProvider

EXPRESSION_FUNCTIONS = ["address", "address_geometry", "property", "property_geometry"]
ALGORITHMS = [
    "download_addresses_bounding",
    "download_addresses_polygons",
    "download_properties_bounding",
    "download_properties_polygons",
]


def test_expression_functions_are_registered():
    import lantmateriet_qgis.core.functions  # noqa: F401

    for name in EXPRESSION_FUNCTIONS:
        assert QgsExpression.isFunctionName(name), name
        assert QgsExpression.functionIndex(name) >= 0, name


def test_processing_provider_loads_algorithms():
    provider = LantmaterietProvider()
    registry = QgsApplication.processingRegistry()

    assert registry.addProvider(provider)
    try:
        assert {a.name() for a in provider.algorithms()} == set(ALGORITHMS)
        for name in ALGORITHMS:
            assert registry.algorithmById(f"{provider.id()}:{name}") is not None
    finally:
        registry.removeProvider(provider)
