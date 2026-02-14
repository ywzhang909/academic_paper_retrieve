"""Paper Acquisition Skills - Tasks Module.

This module provides background task support using Prefect.

Available tasks:
- extract_metadata: Extract metadata from PDF
- download_pdf: Download PDF from external sources
- build_citation_network: Build citation network
- search_external: Search external databases
- process_uploaded_pdf: Process uploaded PDF end-to-end

Example:
    ```python
    from paper_acquisition_skills.tasks.prefect_tasks import (
        process_paper_upload,
        build_paper_network,
    )

    # Run locally (without Prefect server)
    result = await process_paper_upload("paper_id", "path/to/file.pdf")

    # Or deploy to Prefect server
    # prefect deploy prefect_tasks.py:process_paper_upload
    ```
"""

from paper_acquisition_skills.tasks.prefect_tasks import (
    build_citation_network,
    build_citation_network_task,
    build_paper_network,
    download_pdf_task,
    extract_metadata_task,
    process_paper_upload,
    process_uploaded_pdf_task,
    search_external_task,
    batch_search_papers,
)

__all__ = [
    # Tasks
    "extract_metadata_task",
    "download_pdf_task",
    "build_citation_network_task",
    "search_external_task",
    "process_uploaded_pdf_task",
    # Flows
    "process_paper_upload",
    "build_paper_network",
    "batch_search_papers",
]
