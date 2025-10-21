"""Store name memory service for conversation context."""

from typing import Optional


class StoreMemoryService:
    """Service for remembering store names across tool calls."""
    
    def __init__(self):
        """Initialize memory service."""
        self._last_store_name: Optional[str] = None
    
    def remember(self, store_name: str) -> None:
        """
        Remember a store name.
        
        Args:
            store_name: Store name to remember
        """
        self._last_store_name = store_name
    
    def recall(self) -> Optional[str]:
        """
        Recall the last remembered store name.
        
        Returns:
            Last store name or None
        """
        return self._last_store_name
    
    def clear(self) -> None:
        """Clear the memory."""
        self._last_store_name = None

