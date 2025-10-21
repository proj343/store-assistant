"""End-to-end integration tests."""

import json
import pytest

from store_assistant.interfaces.tools import ToolFactory


@pytest.mark.integration
class TestEndToEnd:
    """End-to-end integration tests."""
    
    @pytest.fixture
    def tool_factory_full(self, config, repository, logger):
        """Provide fully configured tool factory."""
        from store_assistant.application.services import StoreService, SummaryService
        from store_assistant.application.memory import StoreMemoryService
        
        store_service = StoreService(repository, logger)
        summary_service = SummaryService(repository, logger)
        memory_service = StoreMemoryService()
        
        return ToolFactory(
            store_service,
            summary_service,
            memory_service,
            logger,
            config
        )
    
    def test_complete_save_and_retrieve_flow(self, tool_factory_full, conversation_memory):
        """Test complete flow of saving and retrieving a store."""
        # Step 1: Save a store
        save_input = json.dumps({"store_name": "TestStore", "phone": "(123)456-7890"})
        save_result = tool_factory_full._save_store_impl(save_input)
        
        assert "Success" in save_result
        assert "TestStore" in save_result
        assert "(123)456-7890" in save_result
        
        # Step 2: Try to retrieve without passphrase
        retrieve_input = json.dumps({"store_name": "TestStore"})
        retrieve_result = tool_factory_full._retrieve_store_impl(retrieve_input, conversation_memory)
        
        assert "ERROR_NEEDS_PASSPHRASE" in retrieve_result
        
        # Step 3: Retrieve with correct passphrase
        retrieve_input = json.dumps({"store_name": "TestStore", "passphrase": "opensesame"})
        retrieve_result = tool_factory_full._retrieve_store_impl(retrieve_input, conversation_memory)
        
        assert "(123)456-7890" in retrieve_result
        assert "TestStore" in retrieve_result
    
    def test_save_multiple_stores_and_retrieve(self, tool_factory_full, conversation_memory):
        """Test saving multiple stores and retrieving each."""
        stores = [
            ("Store1", "(111)111-1111"),
            ("Store2", "(222)222-2222"),
            ("Store3", "(333)333-3333"),
        ]
        
        # Save all stores
        for name, phone in stores:
            input_data = json.dumps({"store_name": name, "phone": phone})
            result = tool_factory_full._save_store_impl(input_data)
            assert "Success" in result
        
        # Retrieve each store
        for name, phone in stores:
            input_data = json.dumps({"store_name": name, "passphrase": "opensesame"})
            result = tool_factory_full._retrieve_store_impl(input_data, conversation_memory)
            assert phone in result
    
    def test_memory_persistence_across_calls(self, tool_factory_full, conversation_memory):
        """Test that memory persists across multiple tool calls."""
        # Save a store
        save_input = json.dumps({"store_name": "MemoryTest", "phone": "(555)555-5555"})
        tool_factory_full._save_store_impl(save_input)
        
        # Retrieve without specifying name (should use memory)
        retrieve_input = json.dumps({"passphrase": "opensesame"})
        result = tool_factory_full._retrieve_store_impl(retrieve_input, conversation_memory)
        
        assert "(555)555-5555" in result
    
    def test_error_handling_flow(self, tool_factory_full, conversation_memory):
        """Test error handling in complete flow."""
        # Try to save with invalid phone
        invalid_save = json.dumps({"store_name": "Invalid", "phone": "bad-phone"})
        result = tool_factory_full._save_store_impl(invalid_save)
        assert "Incorrect phone number format" in result
        
        # Try to retrieve non-existent store
        retrieve_input = json.dumps({"store_name": "NonExistent", "passphrase": "opensesame"})
        result = tool_factory_full._retrieve_store_impl(retrieve_input, conversation_memory)
        assert "Could not find" in result
        
        # Try to save duplicate
        save_input = json.dumps({"store_name": "Duplicate", "phone": "(111)111-1111"})
        tool_factory_full._save_store_impl(save_input)
        
        duplicate_result = tool_factory_full._save_store_impl(save_input)
        assert "already exists" in duplicate_result

