"""Domain models representing core business entities."""

from dataclasses import dataclass
from datetime import datetime


class StoreNotFoundError(Exception):
    """Raised when a store cannot be found."""
    
    def __init__(self, store_name: str):
        self.store_name = store_name
        super().__init__(f"Store '{store_name}' not found")


class DuplicateStoreError(Exception):
    """Raised when attempting to create a store that already exists."""
    
    def __init__(self, store_name: str):
        self.store_name = store_name
        super().__init__(f"Store '{store_name}' already exists")


class InvalidPhoneFormatError(Exception):
    """Raised when phone number format is invalid."""
    
    def __init__(self, phone: str):
        self.phone = phone
        super().__init__(
            f"Invalid phone number format: '{phone}'. Expected format: (123)456-7890"
        )


class InvalidStoreNameError(Exception):
    """Raised when store name is invalid."""
    
    def __init__(self, store_name: str, reason: str):
        self.store_name = store_name
        self.reason = reason
        super().__init__(f"Invalid store name '{store_name}': {reason}")


@dataclass(frozen=True)
class Store:
    """Immutable store entity."""
    
    name: str
    phone: str
    
    def __post_init__(self):
        """Validate store data on creation."""
        if not self.name or not self.name.strip():
            raise InvalidStoreNameError(self.name, "Store name cannot be empty")
        
        if not self.phone:
            raise InvalidPhoneFormatError(self.phone)
    
    def matches_name(self, name: str) -> bool:
        """Check if store name matches (case-insensitive)."""
        return self.name.lower() == name.lower()


@dataclass(frozen=True)
class Summary:
    """Immutable conversation summary entity."""
    
    content: str
    timestamp: datetime
    
    @classmethod
    def create(cls, content: str) -> "Summary":
        """Factory method to create a summary with current timestamp."""
        return cls(content=content, timestamp=datetime.now())
    
    def to_dict(self) -> dict:
        """Convert summary to dictionary for persistence."""
        return {
            "summary": self.content,
            "timestamp": self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Summary":
        """Create summary from dictionary."""
        return cls(
            content=data["summary"],
            timestamp=datetime.fromisoformat(data["timestamp"])
        )

