"""Paper Acquisition Skills - Core Exceptions.

This module defines the exception hierarchy for the PAS application.
All custom exceptions inherit from PASException which provides:
- Consistent error message format
- Error codes for programmatic error handling
- Integration with FastAPI error handlers

Exception Hierarchy:
- PASException (base)
  ├── ValidationError
  ├── NotFoundError
  ├── PDFProcessingError
  ├── ExternalAPIError
  ├── DataSourceError
  ├── WorkflowError
  ├── AuthenticationError
  ├── AuthorizationError
  ├── RateLimitError
  ├── DatabaseError
  └── ConfigurationError
"""

from __future__ import annotations


class PASException(Exception):
    """Base exception for PAS (Paper Acquisition Skills).
    
    All custom exceptions should inherit from this class to ensure
    consistent error handling across the application.
    
    Attributes:
        message: Human-readable error message
        code: Machine-readable error code for programmatic handling
    """

    def __init__(self, message: str, code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.code = code or "unknown_error"


class ValidationError(PASException):
    """Raised when input validation fails.
    
    This exception is used when user-provided input does not meet
    validation requirements (e.g., invalid UUID format, missing required fields).
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "validation_error")


class NotFoundError(PASException):
    """Raised when a requested resource cannot be found.
    
    Attributes:
        resource: Type of resource (e.g., "Paper", "Collection", "Tag")
        identifier: The value used to search for the resource (ID, name, etc.)
    
    Example:
        raise NotFoundError("Paper", "123e4567-e89b-12d3-a456-426614174000")
    """

    def __init__(self, resource: str, identifier: str) -> None:
        super().__init__(
            f"{resource} with id '{identifier}' not found",
            "not_found",
        )
        self.resource = resource
        self.identifier = identifier


class PDFProcessingError(PASException):
    """Raised when PDF processing fails.
    
    This exception covers various PDF-related errors:
    - File is not a valid PDF
    - PDF is corrupted or password-protected
    - Metadata extraction fails
    - Text extraction fails
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "pdf_processing_error")


class ExternalAPIError(PASException):
    """Raised when an external API call fails.
    
    This exception is used when third-party services (OpenAlex, Semantic Scholar,
    CrossRef, etc.) return errors or are unavailable.
    
    Attributes:
        service: Name of the external service
        original_message: Error message from the external service
    """

    def __init__(self, service: str, message: str) -> None:
        super().__init__(
            f"Error from {service}: {message}",
            "external_api_error",
        )
        self.service = service


class DataSourceError(PASException):
    """Raised when a data source operation fails.
    
    This exception is specifically for errors related to data sources
    like OpenAlex, Semantic Scholar, arXiv, Unpaywall, etc.
    
    Common causes:
    - Network timeout
    - Rate limiting
    - Invalid API response format
    - Service unavailable
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "data_source_error")


class WorkflowError(PASException):
    """Raised when a workflow execution fails.
    
    This exception is used when automated workflows (like PDF processing
    pipelines) encounter errors during execution.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "workflow_error")


class AuthenticationError(PASException):
    """Raised when authentication fails.
    
    This exception is used for authentication-related errors,
    such as invalid credentials or missing authentication tokens.
    """

    def __init__(self, message: str = "Authentication failed") -> None:
        super().__init__(message, "authentication_error")


class AuthorizationError(PASException):
    """Raised when user lacks permission for an operation.
    
    This exception is used when a user is authenticated but not
    authorized to perform a specific action.
    """

    def __init__(self, message: str = "Permission denied") -> None:
        super().__init__(message, "authorization_error")


class RateLimitError(PASException):
    """Raised when API rate limit is exceeded.
    
    This exception is used when too many requests are made to
    external services within a time window.
    
    Attributes:
        service: Name of the service with rate limit
        retry_after: Seconds until the rate limit resets (optional)
    """

    def __init__(self, service: str, retry_after: int | None = None) -> None:
        message = f"Rate limit exceeded for {service}"
        if retry_after:
            message += f". Retry after {retry_after} seconds"
        super().__init__(message, "rate_limit_error")
        self.retry_after = retry_after


class DatabaseError(PASException):
    """Raised when a database operation fails.
    
    This exception covers various database-related errors:
    - Connection failures
    - Query execution errors
    - Constraint violations
    - Transaction rollbacks
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "database_error")


class ConfigurationError(PASException):
    """Raised when application configuration is invalid.
    
    This exception is used when:
    - Required environment variables are missing
    - Configuration values are invalid
    - Configuration files cannot be parsed
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "configuration_error")


class FileStorageError(PASException):
    """Raised when file storage operations fail.
    
    This exception is used for errors related to:
    - File uploads
    - File downloads
    - File deletion
    - Storage quota exceeded
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "file_storage_error")


class RSSParseError(PASException):
    """Raised when RSS/Atom feed parsing fails.
    
    This exception is used when:
    - Feed format is invalid
    - Feed URL is unreachable
    - Feed content cannot be parsed
    """

    def __init__(self, message: str) -> None:
        super().__init__(message, "rss_parse_error")
