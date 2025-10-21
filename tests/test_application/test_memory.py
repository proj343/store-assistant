"""Tests for memory service."""

from store_assistant.application.memory import StoreMemoryService


class TestStoreMemoryService:
    """Tests for StoreMemoryService."""
    
    def test_remember_and_recall(self):
        """Test remembering and recalling store name."""
        memory_service = StoreMemoryService()
        
        memory_service.remember("TestStore")
        assert memory_service.recall() == "TestStore"
    
    def test_recall_empty_initially(self):
        """Test that recall returns None initially."""
        memory_service = StoreMemoryService()
        assert memory_service.recall() is None
    
    def test_clear_memory(self):
        """Test clearing memory."""
        memory_service = StoreMemoryService()
        
        memory_service.remember("TestStore")
        assert memory_service.recall() == "TestStore"
        
        memory_service.clear()
        assert memory_service.recall() is None
    
    def test_overwrite_memory(self):
        """Test overwriting stored name."""
        memory_service = StoreMemoryService()
        
        memory_service.remember("Store1")
        assert memory_service.recall() == "Store1"
        
        memory_service.remember("Store2")
        assert memory_service.recall() == "Store2"
        
        memory_service.remember("Store3")
        assert memory_service.recall() == "Store3"
    
    def test_remember_empty_string(self):
        """Test remembering empty string."""
        memory_service = StoreMemoryService()
        
        memory_service.remember("")
        assert memory_service.recall() == ""
    
    def test_multiple_instances_independent(self):
        """Test that multiple instances are independent."""
        memory1 = StoreMemoryService()
        memory2 = StoreMemoryService()
        
        memory1.remember("Store1")
        memory2.remember("Store2")
        
        assert memory1.recall() == "Store1"
        assert memory2.recall() == "Store2"

