"""Tests for domain models."""

import pytest
from datetime import datetime

from store_assistant.domain.models import (
    Store,
    Summary,
    InvalidStoreNameError,
)


class TestStore:
    """Tests for Store domain model."""
    
    def test_create_valid_store(self):
        """Test creating a valid store."""
        store = Store(name="Test Store", phone="(123)456-7890")
        assert store.name == "Test Store"
        assert store.phone == "(123)456-7890"
    
    def test_store_immutability(self):
        """Test that Store is immutable."""
        store = Store(name="Test", phone="(123)456-7890")
        with pytest.raises(AttributeError):
            store.name = "New Name"
    
    def test_store_matches_name_case_insensitive(self):
        """Test case-insensitive name matching."""
        store = Store(name="TestStore", phone="(123)456-7890")
        assert store.matches_name("teststore")
        assert store.matches_name("TESTSTORE")
        assert store.matches_name("TestStore")
    
    def test_store_invalid_empty_name(self):
        """Test that empty name raises error."""
        with pytest.raises(InvalidStoreNameError):
            Store(name="", phone="(123)456-7890")
    
    def test_store_invalid_whitespace_name(self):
        """Test that whitespace-only name raises error."""
        with pytest.raises(InvalidStoreNameError):
            Store(name="   ", phone="(123)456-7890")


class TestSummary:
    """Tests for Summary domain model."""
    
    def test_create_summary(self):
        """Test creating a summary."""
        summary = Summary.create("Test summary content")
        assert summary.content == "Test summary content"
        assert isinstance(summary.timestamp, datetime)
    
    def test_summary_immutability(self):
        """Test that Summary is immutable."""
        summary = Summary.create("Test")
        with pytest.raises(AttributeError):
            summary.content = "New content"
    
    def test_summary_to_dict(self):
        """Test converting summary to dictionary."""
        summary = Summary.create("Test content")
        data = summary.to_dict()
        
        assert "summary" in data
        assert "timestamp" in data
        assert data["summary"] == "Test content"
    
    def test_summary_from_dict(self):
        """Test creating summary from dictionary."""
        data = {
            "summary": "Test content",
            "timestamp": "2025-01-01T12:00:00"
        }
        summary = Summary.from_dict(data)
        
        assert summary.content == "Test content"
        assert isinstance(summary.timestamp, datetime)

