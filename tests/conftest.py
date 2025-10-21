"""Shared pytest fixtures for all tests."""

import warnings
import pytest
from unittest.mock import MagicMock

# Suppress all deprecation warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from langchain.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI

from store_assistant.infrastructure.config import Config
from store_assistant.infrastructure.repositories import JsonStoreRepository
from store_assistant.infrastructure.logging import NullLogger
from store_assistant.application.services import StoreService, SummaryService
from store_assistant.application.memory import StoreMemoryService


# ============================================================================
# FILE AND PATH FIXTURES
# ============================================================================

@pytest.fixture
def test_db_file(tmp_path):
    """Provide a temporary database file."""
    db_file = tmp_path / "test_db.json"
    yield str(db_file)
    if db_file.exists():
        db_file.unlink()


@pytest.fixture
def test_trace_file(tmp_path):
    """Provide a temporary trace log file."""
    trace_file = tmp_path / "test_trace.log"
    yield str(trace_file)
    if trace_file.exists():
        trace_file.unlink()


# ============================================================================
# CONFIGURATION FIXTURES
# ============================================================================

@pytest.fixture
def config(test_db_file, test_trace_file):
    """Provide test configuration."""
    return Config.for_testing(
        db_file=test_db_file,
        trace_file=test_trace_file
    )


# ============================================================================
# INFRASTRUCTURE FIXTURES
# ============================================================================

@pytest.fixture
def repository(test_db_file):
    """Provide a repository instance."""
    return JsonStoreRepository(test_db_file)


@pytest.fixture
def logger():
    """Provide a null logger for testing."""
    return NullLogger()


# ============================================================================
# APPLICATION FIXTURES
# ============================================================================

@pytest.fixture
def store_service(repository, logger):
    """Provide a store service instance."""
    return StoreService(repository, logger)


@pytest.fixture
def summary_service(repository, logger):
    """Provide a summary service instance."""
    return SummaryService(repository, logger)


@pytest.fixture
def memory_service():
    """Provide a memory service instance."""
    return StoreMemoryService()


# ============================================================================
# INTERFACE FIXTURES
# ============================================================================

@pytest.fixture
def mock_llm():
    """Provide a mocked LLM."""
    llm = MagicMock(spec=ChatOpenAI)
    return llm


@pytest.fixture
def conversation_memory():
    """Provide conversation memory."""
    return ConversationBufferMemory(memory_key="chat_history")

