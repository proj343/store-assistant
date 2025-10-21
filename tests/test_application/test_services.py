"""Tests for application services."""

import pytest
from datetime import datetime

from store_assistant.domain.models import (
    InvalidStoreNameError,
    InvalidPhoneFormatError,
    DuplicateStoreError,
    StoreNotFoundError,
)


class TestStoreService:
    """Tests for StoreService."""
    
    def test_create_store_success(self, store_service):
        """Test successfully creating a store."""
        store = store_service.create_store("Test Store", "(123)456-7890")
        
        assert store.name == "Test Store"
        assert store.phone == "(123)456-7890"
    
    def test_create_store_validates_name(self, store_service):
        """Test that service validates store name."""
        with pytest.raises(InvalidStoreNameError):
            store_service.create_store("", "(123)456-7890")
        
        with pytest.raises(InvalidStoreNameError):
            store_service.create_store("   ", "(123)456-7890")
    
    def test_create_store_validates_phone(self, store_service):
        """Test that service validates phone number."""
        with pytest.raises(InvalidPhoneFormatError):
            store_service.create_store("Test", "invalid-phone")
        
        with pytest.raises(InvalidPhoneFormatError):
            store_service.create_store("Test", "123-456-7890")
    
    def test_create_store_trims_name(self, store_service):
        """Test that service trims whitespace from store name."""
        store = store_service.create_store("  Test Store  ", "(123)456-7890")
        assert store.name == "Test Store"
    
    def test_create_duplicate_store_raises_error(self, store_service):
        """Test that creating duplicate store raises error."""
        store_service.create_store("Test", "(123)456-7890")
        
        with pytest.raises(DuplicateStoreError):
            store_service.create_store("Test", "(111)111-1111")
    
    def test_get_store_success(self, store_service):
        """Test successfully retrieving a store."""
        store_service.create_store("Test", "(123)456-7890")
        
        retrieved = store_service.get_store("Test")
        assert retrieved.name == "Test"
        assert retrieved.phone == "(123)456-7890"
    
    def test_get_store_case_insensitive(self, store_service):
        """Test that get_store is case-insensitive."""
        store_service.create_store("TestStore", "(123)456-7890")
        
        retrieved = store_service.get_store("teststore")
        assert retrieved.name == "TestStore"
    
    def test_get_nonexistent_store_raises_error(self, store_service):
        """Test that getting nonexistent store raises error."""
        with pytest.raises(StoreNotFoundError) as exc_info:
            store_service.get_store("Nonexistent")
        
        assert "Nonexistent" in str(exc_info.value)
    
    def test_store_exists(self, store_service):
        """Test checking if store exists."""
        store_service.create_store("Test", "(123)456-7890")
        
        assert store_service.store_exists("Test")
        assert store_service.store_exists("test")  # Case insensitive
        assert not store_service.store_exists("Nonexistent")


class TestSummaryService:
    """Tests for SummaryService."""
    
    def test_save_summary(self, summary_service):
        """Test saving a summary."""
        summary = summary_service.save_summary("Test summary content")
        
        assert summary.content == "Test summary content"
        assert isinstance(summary.timestamp, datetime)
    
    def test_save_multiple_summaries(self, summary_service):
        """Test saving multiple summaries."""
        summary1 = summary_service.save_summary("First summary")
        summary2 = summary_service.save_summary("Second summary")
        
        assert summary1.content == "First summary"
        assert summary2.content == "Second summary"
        # Timestamps should be different (or at least not fail)
        assert summary1.timestamp <= summary2.timestamp

