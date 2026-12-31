import json
from typing import Any, Optional

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsFeature,
    QgsFeatureRequest,
    QgsFeatureSink,
    QgsField,
    QgsFields,
    QgsGeometry,
    QgsProcessing,
    QgsProcessingAlgorithm,
    QgsProcessingContext,
    QgsProcessingException,
    QgsProcessingFeatureSource,
    QgsProcessingFeedback,
    QgsProcessingParameterExtent,
    QgsProcessingParameterFeatureSink,
    QgsProcessingParameterFeatureSource,
    QgsRectangle,
    QgsReferencedGeometry,
    QgsWkbTypes,
)
from qgis.PyQt.QtCore import QMetaType

from lantmateriet_qgis.core.clients import (
    BelagenhetsadressDirektClient,
)
from lantmateriet_qgis.core.clients.belagenhetsadressdirekt import (
    BelagenhetsadressReference,
    BelagenhetsadressTotal,
)
from lantmateriet_qgis.core.settings import Settings

JSON_FIELD_NAMES = [
    "adressplatsattribut",
    "adressplatsnamn",
    "adressomrade",
    "gardsadressomrade",
    "adressplatsanmarkning",
    "adressattAnlaggning",
    "distriktstillhorighet",
    "registerenhetsreferens",
]


def create_fields(as_text: bool) -> QgsFields:
    """Create the output fields, optionally with JSON stored as text.

    Some formats (GeoJSON, Shapefile) can't store map/list fields.
    """
    result = QgsFields()
    result.append(QgsField("objektidentitet", QMetaType.Type.QString))
    for name in JSON_FIELD_NAMES:
        if as_text:
            result.append(QgsField(name, QMetaType.Type.QString))
        elif name == "adressplatsanmarkning":
            result.append(
                QgsField(
                    name,
                    QMetaType.Type.QVariantList,
                    "json",
                    subType=QMetaType.Type.QVariantMap,
                )
            )
        else:
            result.append(QgsField(name, QMetaType.Type.QVariantMap, "json"))
    return result


fields = create_fields(as_text=False)
text_fields = create_fields(as_text=True)


def to_feature(
    address: BelagenhetsadressTotal, output_fields: QgsFields = fields
) -> QgsFeature:
    as_text = output_fields.field("adressplatsattribut").type() == QMetaType.Type.QString
    feature = QgsFeature(output_fields)
    feature.setGeometry(address["geometry"])
    values = [
        address["objektidentitet"],
        address["adressplatsattribut"],
        address.get("adressplatsnamn"),
        address.get("adressomrade"),
        address.get("gardsadressomrade"),
        address.get("adressplatsanmarkning", []),
        address.get("adressattAnlaggning"),
        address.get("distriktstillhorighet"),
        address["registerenhetsreferens"],
    ]
    if as_text:
        values = [
            v if i == 0 or v is None else json.dumps(v, ensure_ascii=False)
            for i, v in enumerate(values)
        ]
    feature.setAttributes(values)
    return feature

class AbstractDownloadPropertiesAlgorithm(QgsProcessingAlgorithm):
    OUTPUT = "OUTPUT"

    def group(self) -> str:
        return "Nedladdning"

    def groupId(self) -> str:
        return "downloading"

    def helpUrl(self) -> str:
        return f"https://qgissverige.github.io/lantmateriet-qgis-plugin/usage/algoritmer/{self.name().replace('_', '-')}/"

    def initAlgorithm(self, config: Optional[dict[str, Any]] = None):
        self.addParameter(
            QgsProcessingParameterFeatureSink(
                self.OUTPUT, "Output layer", QgsProcessing.SourceType.TypeVectorPoint
            )
        )

    def load_sink(
        self,
        parameters: dict[str, Any],
        context: QgsProcessingContext,
    ) -> tuple[QgsFeatureSink, str, QgsFields]:
        crs = QgsCoordinateReferenceSystem.fromEpsgId(3006)
        error: Exception | None = None
        # Fall back to text fields for formats that can't store JSON (e.g. GeoJSON, Shapefile)
        for output_fields in (fields, text_fields):
            try:
                (sink, dest_id) = self.parameterAsSink(
                    parameters,
                    self.OUTPUT,
                    context,
                    output_fields,
                    QgsWkbTypes.Type.Point,
                    crs,
                )
            except QgsProcessingException as e:
                error = e
                continue
            if sink is not None:
                return sink, dest_id, output_fields

        raise error or QgsProcessingException(
            self.invalidSinkError(parameters, self.OUTPUT)
        )

    @classmethod
    def add_address_objects(
        cls,
        sink: QgsFeatureSink,
        output_fields: QgsFields,
        references: list[BelagenhetsadressReference],
        feedback: QgsProcessingFeedback,
        client: BelagenhetsadressDirektClient,
        from_: float,
    ):
        feedback.pushInfo("Fetching address geometries...")
        references_chunks = [
            references[i : i + BelagenhetsadressDirektClient.MAX_GET_MANY]
            for i in range(
                0, len(references), BelagenhetsadressDirektClient.MAX_GET_MANY
            )
        ]
        total = (100.0 - from_) / len(references_chunks) if references_chunks else 0
        for current, chunk in enumerate(references_chunks):
            if feedback.isCanceled():
                return dict()

            objects = client.get_many(
                [ref["objektidentitet"] for ref in chunk], "total"
            )
            features = [to_feature(obj, output_fields) for obj in objects]
            sink.addFeatures(features, QgsFeatureSink.Flag.FastInsert)

            feedback.setProgress(from_ + int(current * total))


class DownloadAddressesPolygonAlgorithm(AbstractDownloadPropertiesAlgorithm):
    INPUT = "INPUT"

    def name(self) -> str:
        return "download_addresses_polygons"

    def displayName(self) -> str:
        return "Hämta adresser inom polygoner"

    def shortHelpString(self) -> str:
        return "Hämtar alla adresser som finns inom givna polygoner"

    def initAlgorithm(self, config: Optional[dict[str, Any]] = None):
        self.addParameter(
            QgsProcessingParameterFeatureSource(
                self.INPUT,
                "Input layer",
                [QgsProcessing.SourceType.TypeVectorPolygon],
            )
        )

        super().initAlgorithm(config)

    def processAlgorithm(
        self,
        parameters: dict[str, Any],
        context: QgsProcessingContext,
        feedback: QgsProcessingFeedback,
    ) -> dict[str, Any]:
        source: QgsProcessingFeatureSource | None = self.parameterAsSource(
            parameters, self.INPUT, context
        )
        if source is None:
            raise QgsProcessingException(
                self.invalidSourceError(parameters, self.INPUT)
            )

        (sink, dest_id, output_fields) = self.load_sink(parameters, context)

        s = Settings.load_from_settings()
        if (
            not s.ovrig_enabled
            or not s.belagenhetsadress_direkt_enabled
            or not s.ovrig_authcfg
        ):
            raise QgsProcessingException(
                "Belägenhetsadress Direkt is not enabled in the settings"
            )
        client = BelagenhetsadressDirektClient(s.ovrig_url, s.ovrig_authcfg, feedback)

        feedback.pushInfo("Fetching address references within polygons...")
        references: dict[str, BelagenhetsadressReference] = {}

        total = 50.0 / source.featureCount() if source.featureCount() else 0
        req = QgsFeatureRequest()
        req.setFeedback(feedback)
        req.setNoAttributes()
        for current, feature in enumerate(source.getFeatures(req)):
            if feedback.isCanceled():
                return dict()

            geom = feature.geometry()
            if geom is None:
                continue

            refs = client.get_references_from_geometry(
                QgsReferencedGeometry(geom, source.sourceCrs())
            )
            references.update({ref["objektidentitet"]: ref for ref in refs})

            feedback.setProgress(int(current * total))

        self.add_address_objects(
            sink, output_fields, list(references.values()), feedback, client, 50.0
        )

        return {self.OUTPUT: dest_id}

    def createInstance(self):
        return self.__class__()


class DownloadAddressesBoundingAlgorithm(AbstractDownloadPropertiesAlgorithm):
    EXTENT = "EXTENT"

    def name(self) -> str:
        return "download_addresses_bounding"

    def displayName(self) -> str:
        return "Hämta adresser inom ett område"

    def shortHelpString(self) -> str:
        return "Hämtar alla adresser som finns inom ett givet område"

    def initAlgorithm(self, config: Optional[dict[str, Any]] = None):
        self.addParameter(
            QgsProcessingParameterExtent(
                self.EXTENT,
                "Extent",
            )
        )

        super().initAlgorithm(config)

    def processAlgorithm(
        self,
        parameters: dict[str, Any],
        context: QgsProcessingContext,
        feedback: QgsProcessingFeedback,
    ) -> dict[str, Any]:
        extent: QgsRectangle | None = self.parameterAsExtent(
            parameters,
            self.EXTENT,
            context,
            crs=QgsCoordinateReferenceSystem.fromEpsgId(3006),
        )
        if extent is None:
            raise QgsProcessingException("Invalid extent provided")

        (sink, dest_id, output_fields) = self.load_sink(parameters, context)

        s = Settings.load_from_settings()
        if (
            not s.ovrig_enabled
            or not s.belagenhetsadress_direkt_enabled
            or not s.ovrig_authcfg
        ):
            raise QgsProcessingException(
                "Belägenhetsadress Direkt is not enabled in the settings"
            )
        client = BelagenhetsadressDirektClient(s.ovrig_url, s.ovrig_authcfg, feedback)

        feedback.pushInfo("Fetching address references within extent...")
        references = client.get_references_from_geometry(QgsGeometry.fromRect(extent))
        feedback.setProgress(20.0)

        self.add_address_objects(
            sink, output_fields, references, feedback, client, 20.0
        )

        return {self.OUTPUT: dest_id}

    def createInstance(self):
        return self.__class__()
