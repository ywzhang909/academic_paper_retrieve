"""Tests for core configuration and exceptions."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from pydantic import ValidationError

from paper_acquisition_skills.core.config import Settings, get_settings
from paper_acquisition_skills.core.exceptions import (
    ExternalAPIError,
    NotFoundError,
    PASException,
    PDFProcessingError,
    ValidationError as PASValidationError,
    WorkflowError,
)


class TestSettings:
    """Tests for Settings configuration."""

    def test_settings_values_from_env(self):
        """Test that settings are loaded from environment/.env file."""
        # These values come from .env file
        settings = Settings()
        
        # Verify settings are loaded (values from .env)
        assert settings.app_name == "Paper Acquisition Skills"
        assert settings.app_version == "0.1.0"
        # debug=true in .env file
        assert settings.debug is True
        assert settings.database_echo is False
        assert settings.max_upload_size == 104857600
        assert settings.secret_key == "your-secret-key-change-in-production"
        assert settings.meilisearch_api_key == "pas_meili_master_key"

    def test_custom_settings(self):
        """Test custom settings values."""
        # Note: Fields with env aliases (DEBUG, SECRET_KEY, etc.) read from .env
        # Only fields without aliases can be overridden in constructor
        settings = Settings(
            app_name="Custom App",
            app_version="1.0.0",
            database_echo=True,
            upload_dir=Path("./custom_uploads"),
            max_upload_size=209715200,
        )

        assert settings.app_name == "Custom App"
        assert settings.app_version == "1.0.0"
        # debug comes from .env file (true)
        assert settings.debug is True
        assert settings.database_echo is True
        assert settings.upload_dir == Path("./custom_uploads")
        assert settings.max_upload_size == 209715200

    def test_database_url_parsing(self):
        """Test database URL parsing."""
        settings = Settings(
            database_url="postgresql+asyncpg://user:pass@localhost:5432/testdb",
            secret_key="test",
            meilisearch_api_key="test",
        )
        
        assert "postgresql+asyncpg" in settings.async_database_url

    def test_upload_dir_path_conversion(self):
        """Test upload directory path conversion."""
        settings = Settings(
            upload_dir="./test_uploads",
            secret_key="test",
            meilisearch_api_key="test",
        )
        
        assert isinstance(settings.upload_dir, Path)

    def test_optional_api_keys(self):
        """Test optional API keys."""
        settings = Settings(
            secret_key="test",
            meilisearch_api_key="test",
            openalex_api_key=None,
            semantic_scholar_api_key=None,
        )
        
        assert settings.openalex_api_key is None
        assert settings.semantic_scholar_api_key is None


class TestGetSettings:
    """Tests for get_settings function."""

    def test_get_settings_returns_singleton(self):
        """Test that get_settings returns cached settings."""
        settings1 = get_settings()
        settings2 = get_settings()
        
        assert settings1 is settings2

    def test_get_settings_reads_from_env(self):
        """Test that get_settings reads values from environment."""
        # Values from .env file
        settings = get_settings()
        
        assert settings.debug is True  # From .env
        assert settings.secret_key == "your-secret-key-change-in-production"  # From .env


class TestExceptions:
    """Tests for custom exceptions."""

    def test_pas_exception_base(self):
        """Test PASException base class."""
        exc = PASException("Test error", "test_code")
        
        assert str(exc) == "Test error"
        assert exc.message == "Test error"
        assert exc.code == "test_code"

    def test_validation_error(self):
        """Test ValidationError exception."""
        exc = PASValidationError("Invalid input")
        
        assert str(exc) == "Invalid input"
        assert exc.code == "validation_error"
        assert isinstance(exc, PASException)

    def test_not_found_error(self):
        """Test NotFoundError exception."""
        exc = NotFoundError("Paper", "123e4567-e89b-12d3-a456-426614174000")
        
        assert "Paper" in str(exc)
        assert "123e4567-e89b-12d3-a456-426614174000" in str(exc)
        assert exc.code == "not_found"

    def test_pdf_processing_error(self):
        """Test PDFProcessingError exception."""
        exc = PDFProcessingError("Corrupted PDF file")
        
        assert str(exc) == "Corrupted PDF file"
        assert exc.code == "pdf_processing_error"

    def test_external_api_error(self):
        """Test ExternalAPIError exception."""
        exc = ExternalAPIError("OpenAlex", "Rate limit exceeded")
        
        assert "OpenAlex" in str(exc)
        assert "Rate limit exceeded" in str(exc)
        assert exc.code == "external_api_error"

    def test_workflow_error(self):
        """Test WorkflowError exception."""
        exc = WorkflowError("Workflow execution failed")
        
        assert str(exc) == "Workflow execution failed"
        assert exc.code == "workflow_error"

    def test_exception_inheritance(self):
        """Test that all exceptions inherit from PASException."""
        exceptions = [
            PASValidationError("test"),
            NotFoundError("test", "id"),
            PDFProcessingError("test"),
            ExternalAPIError("test", "test"),
            WorkflowError("test"),
        ]
        
        for exc in exceptions:
            assert isinstance(exc, PASException)
            assert isinstance(exc, Exception)

    def test_exception_chaining(self):
        """Test exception chaining capabilities."""
        try:
            try:
                raise ValueError("Original error")
            except ValueError as e:
                raise PDFProcessingError("PDF processing failed") from e
        except PDFProcessingError as e:
            assert e.__cause__ is not None
            assert isinstance(e.__cause__, ValueError)


class TestExceptionFormatting:
    """Tests for exception message formatting."""

    def test_not_found_error_formatting(self):
        """Test NotFoundError message formatting."""
        exc = NotFoundError("User", "user-123")
        message = str(exc)
        
        assert "User" in message
        assert "user-123" in message
        assert "not found" in message.lower()

    def test_external_api_error_formatting(self):
        """Test ExternalAPIError message formatting."""
        exc = ExternalAPIError("Semantic Scholar", "Connection timeout")
        message = str(exc)
        
        assert "Semantic Scholar" in message
        assert "Connection timeout" in message
        assert "Error from" in message


class TestSettingsValidation:
    """Tests for settings validation."""

    def test_settings_env_precedence(self):
        """Test that environment variables take precedence over defaults."""
        # Fields with env aliases read from .env file
        settings = Settings()

        # These values come from .env file
        assert settings.secret_key == "your-secret-key-change-in-production"
        assert settings.meilisearch_api_key == "pas_meili_master_key"
        assert settings.debug is True
        assert "postgresql" in settings.database_url

    def test_settings_path_conversion(self):
        """Test that string paths are converted to Path objects."""
        settings = Settings(
            upload_dir="./my_uploads",
            secret_key="test",
            meilisearch_api_key="test",
        )
        
        assert isinstance(settings.upload_dir, Path)
        assert str(settings.upload_dir) == str(Path("./my_uploads"))

    def test_optional_fields_none(self):
        """Test that optional fields can be None."""
        settings = Settings(
            secret_key="test",
            meilisearch_api_key="test",
            openalex_api_key=None,
            semantic_scholar_api_key=None,
        )
        
        assert settings.openalex_api_key is None
        assert settings.semantic_scholar_api_key is None

    def test_database_url_from_env(self):
        """Test that database URL comes from environment."""
        settings = Settings()

        # database_url comes from .env file
        assert "postgresql" in settings.database_url

    def test_numeric_settings(self):
        """Test numeric settings are properly typed."""
        settings = Settings(
            max_upload_size=50000000,
            access_token_expire_minutes=60,
            secret_key="test",
            meilisearch_api_key="test",
        )
        
        assert settings.max_upload_size == 50000000
        assert settings.access_token_expire_minutes == 60
        assert isinstance(settings.max_upload_size, int)
