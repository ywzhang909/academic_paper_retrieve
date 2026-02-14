"""Paper Acquisition Skills - Data Sources.

This module provides integrations with various academic data sources.

Available data sources:
- OpenAlex: Free and open catalog of scholarly papers
- Semantic Scholar: AI-powered research tool
- Unpaywall: Open access status database
- arXiv: Preprint archive

Example:
    ```python
    from paper_acquisition_skills.datasources import (
        DataSourceRegistry,
        DataSourceCapability,
    )

    # Get a data source
    source = DataSourceRegistry.get("openalex")

    # Get paper metadata
    result = await source.get_metadata("10.1038/s41586-021-03819-2")
    if result.success:
        print(result.data)
    ```
"""

from paper_acquisition_skills.datasources.base import (
    BaseDataSource,
    DataSourceCapability,
    DataSourceRegistry,
    DataSourceResult,
)

# Import all data sources to register them
from paper_acquisition_skills.datasources import (
    arxiv,
    openalex,
    semantic_scholar,
    unpaywall,
)

__all__ = [
    # Base classes
    "BaseDataSource",
    "DataSourceCapability",
    "DataSourceRegistry",
    "DataSourceResult",
]
