import unittest

from .digital_ocean_spaces import (
    DigitalOceanSpacesIntegrationTests,
    StorageInterfaceCreationTests,
)
from .list_gazettes_pagination_tests import (
    GazettesListingPaginationTests,
    GazettesListingRegressionTests,
)
from .main_tests import MainModuleTests
from .opensearch import (
    IndexInterfaceFactoryFunctionTests,
    OpensearchBasicTests,
    OpensearchIntegrationTests,
)
from .postgresql import (
    CreationDatabaseInterfaceFunctionTests,
    PostgreSQLConnectionTests,
    PostgreSQLTests,
)
from .segmentation_tests import SigpubSegmentationTests
from .text_extraction_task_tests import TextExtractionTaskTests
from .text_extraction_tests import (
    ApacheTikaTextExtractorTest,
    FactoryMethodApacheTikaTest,
)

__all__ = [
    "ApacheTikaTextExtractorTest",
    "CreationDatabaseInterfaceFunctionTests",
    "DigitalOceanSpacesIntegrationTests",
    "FactoryMethodApacheTikaTest",
    "GazettesListingPaginationTests",
    "GazettesListingRegressionTests",
    "IndexInterfaceFactoryFunctionTests",
    "MainModuleTests",
    "OpensearchBasicTests",
    "OpensearchIntegrationTests",
    "PostgreSQLConnectionTests",
    "PostgreSQLTests",
    "SigpubSegmentationTests",
    "StorageInterfaceCreationTests",
    "TextExtractionTaskTests",
    "unittest",
]
