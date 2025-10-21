"""Tests for logging infrastructure."""

from pathlib import Path

from store_assistant.infrastructure.logging import FileTraceLogger


class TestFileTraceLogger:
    """Tests for file-based trace logger."""
    
    def test_logger_creates_file(self, test_trace_file):
        """Test that logger creates log file."""
        logger = FileTraceLogger(test_trace_file)
        logger.log("Test message")
        
        assert Path(test_trace_file).exists()
    
    def test_logger_writes_message(self, test_trace_file):
        """Test that logger writes messages to file."""
        logger = FileTraceLogger(test_trace_file)
        logger.log("Test message")
        
        with open(test_trace_file, 'r') as f:
            content = f.read()
        
        assert "Test message" in content
    
    def test_logger_includes_timestamp(self, test_trace_file):
        """Test that logger includes timestamp in log entries."""
        logger = FileTraceLogger(test_trace_file)
        logger.log("Timestamp test")
        
        with open(test_trace_file, 'r') as f:
            content = f.read()
        
        # Check for ISO format timestamp pattern (contains hyphen and colon)
        assert "-" in content
        assert ":" in content
        assert "Timestamp test" in content
    
    def test_logger_appends_messages(self, test_trace_file):
        """Test that logger appends to existing file."""
        logger = FileTraceLogger(test_trace_file)
        logger.log("First message")
        logger.log("Second message")
        logger.log("Third message")
        
        with open(test_trace_file, 'r') as f:
            lines = f.readlines()
        
        assert len(lines) == 3
        assert "First message" in lines[0]
        assert "Second message" in lines[1]
        assert "Third message" in lines[2]

