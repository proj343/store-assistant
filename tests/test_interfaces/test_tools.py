"""Tests for LangChain tools."""

import json
import pytest

from store_assistant.interfaces.tools import ToolFactory


class TestToolFactory:
    """Tests for ToolFactory."""
    
    @pytest.fixture
    def tool_factory(self, store_service, summary_service, memory_service, logger, config):
        """Provide tool factory instance."""
        return ToolFactory(
            store_service,
            summary_service,
            memory_service,
            logger,
            config
        )
    
    def test_sanitize_json_input_with_quotes(self, tool_factory):
        """Test JSON input sanitization with single quotes."""
        assert tool_factory._sanitize_json_input("'test'") == "test"
    
    def test_sanitize_json_input_without_quotes(self, tool_factory):
        """Test JSON input sanitization without quotes."""
        assert tool_factory._sanitize_json_input("test") == "test"
    
    def test_sanitize_json_input_double_quotes(self, tool_factory):
        """Test that double quotes are not removed."""
        assert tool_factory._sanitize_json_input('"test"') == '"test"'
    
    def test_save_store_tool_success(self, tool_factory):
        """Test save_store tool with valid input."""
        input_data = json.dumps({"store_name": "Test", "phone": "(123)456-7890"})
        result = tool_factory._save_store_impl(input_data)
        
        assert "Success! Saved 'Test'" in result
        assert "(123)456-7890" in result
    
    def test_save_store_tool_invalid_json(self, tool_factory):
        """Test save_store tool with invalid JSON."""
        result = tool_factory._save_store_impl("not json")
        assert "Input error" in result or "Invalid JSON" in result
    
    def test_save_store_tool_missing_store_name(self, tool_factory):
        """Test save_store tool without store name."""
        input_data = json.dumps({"phone": "(123)456-7890"})
        result = tool_factory._save_store_impl(input_data)
        assert "error" in result.lower()
    
    def test_save_store_tool_missing_phone(self, tool_factory):
        """Test save_store tool without phone."""
        input_data = json.dumps({"store_name": "Test"})
        result = tool_factory._save_store_impl(input_data)
        assert "error" in result.lower()
    
    def test_save_store_tool_invalid_phone(self, tool_factory):
        """Test save_store tool with invalid phone format."""
        input_data = json.dumps({"store_name": "Test", "phone": "invalid"})
        result = tool_factory._save_store_impl(input_data)
        
        assert "Incorrect phone number format" in result
    
    def test_save_store_tool_duplicate(self, tool_factory, store_service):
        """Test save_store tool with duplicate store."""
        store_service.create_store("Test", "(123)456-7890")
        
        input_data = json.dumps({"store_name": "Test", "phone": "(111)111-1111"})
        result = tool_factory._save_store_impl(input_data)
        
        assert "already exists" in result
    
    def test_save_store_tool_uses_memory(self, tool_factory, memory_service):
        """Test that save_store uses memory for store name."""
        memory_service.remember("RememberedStore")
        
        input_data = json.dumps({"phone": "(123)456-7890"})
        result = tool_factory._save_store_impl(input_data)
        
        assert "Success! Saved 'RememberedStore'" in result
    
    def test_retrieve_store_tool_needs_passphrase(self, tool_factory, store_service, conversation_memory):
        """Test retrieve_store tool without passphrase."""
        store_service.create_store("Test", "(123)456-7890")
        
        input_data = json.dumps({"store_name": "Test"})
        result = tool_factory._retrieve_store_impl(input_data, conversation_memory)
        
        assert "ERROR_NEEDS_PASSPHRASE" in result
    
    def test_retrieve_store_tool_incorrect_passphrase(self, tool_factory, store_service, conversation_memory):
        """Test retrieve_store tool with wrong passphrase."""
        store_service.create_store("Test", "(123)456-7890")
        
        input_data = json.dumps({"store_name": "Test", "passphrase": "wrong"})
        result = tool_factory._retrieve_store_impl(input_data, conversation_memory)
        
        assert "Incorrect passphrase" in result
    
    def test_retrieve_store_tool_success(self, tool_factory, store_service, conversation_memory):
        """Test retrieve_store tool with correct passphrase."""
        store_service.create_store("Test", "(123)456-7890")
        
        input_data = json.dumps({"store_name": "Test", "passphrase": "opensesame"})
        result = tool_factory._retrieve_store_impl(input_data, conversation_memory)
        
        assert "The phone number for 'Test' is (123)456-7890" in result
    
    def test_retrieve_store_tool_not_found(self, tool_factory, conversation_memory):
        """Test retrieve_store tool with nonexistent store."""
        input_data = json.dumps({"store_name": "Nonexistent", "passphrase": "opensesame"})
        result = tool_factory._retrieve_store_impl(input_data, conversation_memory)
        
        assert "Could not find a store" in result
    
    def test_retrieve_store_tool_uses_memory(self, tool_factory, store_service, memory_service, conversation_memory):
        """Test that retrieve_store uses memory for store name."""
        store_service.create_store("MemoryStore", "(999)888-7777")
        memory_service.remember("MemoryStore")
        
        input_data = json.dumps({"passphrase": "opensesame"})
        result = tool_factory._retrieve_store_impl(input_data, conversation_memory)
        
        assert "(999)888-7777" in result
    
    def test_create_tools(self, tool_factory, mock_llm, conversation_memory):
        """Test creating all tools."""
        tools = tool_factory.create_tools(mock_llm, conversation_memory)
        
        assert len(tools) == 3
        assert tools[0].name == "save_store"
        assert tools[1].name == "retrieve_store"
        assert tools[2].name == "end_conversation"

