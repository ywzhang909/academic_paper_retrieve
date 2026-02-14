"""Paper Acquisition Skills - Core Exceptions."""


class PASException(Exception):
    """Base exception for PAS."""

    def __init__(self, message: str, code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.code = code or "unknown_error"


class ValidationError(PASException):
    """Validation error."""

    def __init__(self, message: str) -> None:
        super().__init__(message, "validation_error")


class NotFoundError(PASException):
    """Resource not found."""

    def __init__(self, resource: str, identifier: str) -> None:
        super().__init__(
            f"{resource} with id '{identifier}' not found",
            "not_found",
        )


class PDFProcessingError(PASException):
    """PDF processing error."""

    def __init__(self, message: str) -> None:
        super().__init__(message, "pdf_processing_error")


class ExternalAPIError(PASException):
    """External API error."""

    def __init__(self, service: str, message: str) -> None:
        super().__init__(
            f"Error from {service}: {message}",
            "external_api_error",
        )


class DataSourceError(PASException):
    """Data source error.

    Raised when a data source (OpenAlex, Semantic Scholar, etc.) fails.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "data_source_error")


class WorkflowError(PASException):
    """Workflow execution error."""

    def __init__(self, message: str) -> None:
        super().__init__(message, "workflow_error")
