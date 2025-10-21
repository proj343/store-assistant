"""Configuration management."""

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    """Application configuration."""
    
    openai_api_key: str
    secret_passphrase: str
    db_file: str
    trace_file: str
    llm_model: str
    llm_temperature: float
    max_iterations: int
    max_off_topic_attempts: int
    summarization_timeout: int
    
    @classmethod
    def from_env(cls, env_file: Optional[str] = None) -> "Config":
        """
        Load configuration from environment variables.
        
        Args:
            env_file: Optional path to .env file
            
        Returns:
            Config instance
        """
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()
        
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            secret_passphrase=os.getenv("SECRET_PASSPHRASE", "opensesame"),
            db_file=os.getenv("DB_FILE", "store_db.json"),
            trace_file=os.getenv("TRACE_FILE", "trace.log"),
            llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            llm_temperature=float(os.getenv("LLM_TEMPERATURE", "0")),
            max_iterations=int(os.getenv("MAX_ITERATIONS", "15")),
            max_off_topic_attempts=int(os.getenv("MAX_OFF_TOPIC_ATTEMPTS", "3")),
            summarization_timeout=int(os.getenv("SUMMARIZATION_TIMEOUT", "15")),
        )
    
    @classmethod
    def for_testing(cls, **overrides) -> "Config":
        """
        Create configuration for testing with sensible defaults.
        
        Args:
            **overrides: Override specific config values
            
        Returns:
            Config instance for testing
        """
        defaults = {
            "openai_api_key": "test-key",
            "secret_passphrase": "opensesame",
            "db_file": "test_db.json",
            "trace_file": "test_trace.log",
            "llm_model": "gpt-4o-mini",
            "llm_temperature": 0.0,
            "max_iterations": 15,
            "max_off_topic_attempts": 3,
            "summarization_timeout": 15,
        }
        defaults.update(overrides)
        return cls(**defaults)

