"""Logging infrastructure."""

from datetime import datetime
from pathlib import Path
from typing import Protocol


class TraceLogger(Protocol):
    """Protocol for trace logging."""
    
    def log(self, message: str) -> None:
        """Log a message."""
        ...


class FileTraceLogger:
    """File-based trace logger."""
    
    def __init__(self, file_path: str):
        """
        Initialize logger.
        
        Args:
            file_path: Path to log file
        """
        self.file_path = Path(file_path)
    
    def log(self, message: str) -> None:
        """
        Log a message with timestamp to file.
        
        Args:
            message: Message to log
        """
        timestamp = datetime.now().isoformat()
        log_entry = f"{timestamp} - {message}\n"
        
        with open(self.file_path, 'a') as f:
            f.write(log_entry)


class NullLogger:
    """Logger that does nothing - useful for testing."""
    
    def log(self, message: str) -> None:
        """Do nothing."""
        pass

