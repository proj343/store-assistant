"""Tests for conversation agent."""

import pytest

from store_assistant.interfaces.agent import ConversationAgent
from store_assistant.interfaces.tools import ToolFactory


class TestConversationAgent:
    """Tests for ConversationAgent."""
    
    @pytest.fixture
    def agent(self, config, store_service, summary_service, memory_service, logger):
        """Provide conversation agent instance."""
        tool_factory = ToolFactory(
            store_service,
            summary_service,
            memory_service,
            logger,
            config
        )
        return ConversationAgent(config, tool_factory, logger)
    
    def test_agent_initialization(self, agent):
        """Test that agent initializes properly."""
        assert agent.llm is not None
        assert agent.memory is not None
        assert agent.executor is not None
        assert len(agent.tools) == 3
    
    def test_agent_has_correct_tools(self, agent):
        """Test that agent has all required tools."""
        tool_names = [tool.name for tool in agent.tools]
        assert "save_store" in tool_names
        assert "retrieve_store" in tool_names
        assert "end_conversation" in tool_names
    
    def test_is_session_ended_with_final_marker(self, agent):
        """Test session end detection with FINAL_SESSION_END."""
        assert agent.is_session_ended("FINAL_SESSION_END: Goodbye!")
        assert agent.is_session_ended("Some text FINAL_SESSION_END more text")
    
    def test_is_session_ended_with_goodbye(self, agent):
        """Test session end detection with goodbye."""
        assert agent.is_session_ended("goodbye")
        assert agent.is_session_ended("Goodbye")
        assert agent.is_session_ended("GOODBYE")
        assert agent.is_session_ended("Goodbye! Have a nice day")
    
    def test_is_session_ended_negative(self, agent):
        """Test that normal messages don't trigger session end."""
        assert not agent.is_session_ended("Hello")
        assert not agent.is_session_ended("Save a store")
        assert not agent.is_session_ended("Retrieve store info")
    
    def test_is_off_topic_response_detected(self, agent):
        """Test off-topic detection with known phrases."""
        assert agent.is_off_topic_response("I can only help with store information")
        assert agent.is_off_topic_response("That seems unrelated")
        assert agent.is_off_topic_response("Sorry, not about stores")
    
    def test_is_off_topic_response_negative(self, agent):
        """Test that normal responses aren't flagged as off-topic."""
        assert not agent.is_off_topic_response("Store saved successfully")
        assert not agent.is_off_topic_response("The phone number is (123)456-7890")
        assert not agent.is_off_topic_response("Please provide the passphrase")
    
    def test_is_off_topic_response_case_insensitive(self, agent):
        """Test that off-topic detection is case-insensitive."""
        assert agent.is_off_topic_response("I CAN ONLY HELP WITH STORE INFORMATION")
        assert agent.is_off_topic_response("THAT SEEMS UNRELATED")

