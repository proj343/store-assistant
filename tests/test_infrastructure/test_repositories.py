"""Tests for repository implementations."""

import pytest
from pathlib import Path

from store_assistant.domain.models import Store, Summary, DuplicateStoreError
from store_assistant.infrastructure.repositories import JsonStoreRepository


class TestJsonStoreRepository:
    """Tests for JSON-based store repository."""
    
    def test_repository_creates_file(self, test_db_file):
        """Test that repository creates database file on initialization."""
        JsonStoreRepository(test_db_file)
        assert Path(test_db_file).exists()
    
    def test_save_store_success(self, repository):
        """Test successfully saving a store."""
        store = Store(name="Test Store", phone="(123)456-7890")
        repository.save_store(store)
        
        retrieved = repository.find_store_by_name("Test Store")
        assert retrieved is not None
        assert retrieved.name == "Test Store"
        assert retrieved.phone == "(123)456-7890"
    
    def test_save_duplicate_store_raises_error(self, repository):
        """Test that saving duplicate store raises DuplicateStoreError."""
        store = Store(name="Test Store", phone="(123)456-7890")
        repository.save_store(store)
        
        with pytest.raises(DuplicateStoreError) as exc_info:
            repository.save_store(store)
        
        assert "Test Store" in str(exc_info.value)
    
    def test_find_store_case_insensitive(self, repository):
        """Test finding store with case-insensitive search."""
        store = Store(name="TestStore", phone="(123)456-7890")
        repository.save_store(store)
        
        # Try different cases
        found_lower = repository.find_store_by_name("teststore")
        found_upper = repository.find_store_by_name("TESTSTORE")
        found_mixed = repository.find_store_by_name("TeStStOrE")
        
        assert found_lower is not None
        assert found_upper is not None
        assert found_mixed is not None
        assert found_lower.name == "TestStore"
    
    def test_find_nonexistent_store(self, repository):
        """Test finding store that doesn't exist returns None."""
        result = repository.find_store_by_name("Nonexistent Store")
        assert result is None
    
    def test_store_exists(self, repository):
        """Test checking if store exists."""
        store = Store(name="Test", phone="(123)456-7890")
        repository.save_store(store)
        
        assert repository.store_exists("Test")
        assert repository.store_exists("test")  # Case insensitive
        assert not repository.store_exists("Nonexistent")
    
    def test_list_all_stores(self, repository):
        """Test listing all stores."""
        store1 = Store(name="Store1", phone="(111)111-1111")
        store2 = Store(name="Store2", phone="(222)222-2222")
        store3 = Store(name="Store3", phone="(333)333-3333")
        
        repository.save_store(store1)
        repository.save_store(store2)
        repository.save_store(store3)
        
        stores = repository.list_all_stores()
        assert len(stores) == 3
        store_names = [s.name for s in stores]
        assert "Store1" in store_names
        assert "Store2" in store_names
        assert "Store3" in store_names
    
    def test_save_summary(self, repository):
        """Test saving a conversation summary."""
        summary = Summary.create("Test summary content")
        repository.save_summary(summary)
        
        summaries = repository.list_all_summaries()
        assert len(summaries) == 1
        assert summaries[0].content == "Test summary content"
    
    def test_list_all_summaries(self, repository):
        """Test listing all summaries."""
        summary1 = Summary.create("First summary")
        summary2 = Summary.create("Second summary")
        
        repository.save_summary(summary1)
        repository.save_summary(summary2)
        
        summaries = repository.list_all_summaries()
        assert len(summaries) == 2
        contents = [s.content for s in summaries]
        assert "First summary" in contents
        assert "Second summary" in contents

