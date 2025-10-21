"""Tests for configuration management."""

from store_assistant.infrastructure.config import Config


class TestConfig:
    """Tests for Config class."""
    
    def test_create_test_config(self):
        """Test creating test configuration with defaults."""
        config = Config.for_testing()
        
        assert config.openai_api_key == "test-key"
        assert config.secret_passphrase == "opensesame"
        assert config.llm_model == "gpt-4o-mini"
        assert config.llm_temperature == 0.0
        assert config.max_iterations == 15
        assert config.max_off_topic_attempts == 3
        assert config.summarization_timeout == 15
    
    def test_config_overrides(self):
        """Test configuration with custom overrides."""
        config = Config.for_testing(
            secret_passphrase="custom_pass",
            llm_model="gpt-4",
            llm_temperature=0.5,
            max_iterations=20
        )
        
        assert config.secret_passphrase == "custom_pass"
        assert config.llm_model == "gpt-4"
        assert config.llm_temperature == 0.5
        assert config.max_iterations == 20
        # Non-overridden values should use defaults
        assert config.openai_api_key == "test-key"
    
    def test_config_immutability(self):
        """Test that config is immutable (frozen dataclass)."""
        config = Config.for_testing()
        
        import pytest
        with pytest.raises(AttributeError):
            config.llm_model = "new-model"

