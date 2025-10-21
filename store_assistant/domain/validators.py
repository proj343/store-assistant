"""Validators for domain entities."""

import re
from typing import Protocol

from .models import InvalidPhoneFormatError, InvalidStoreNameError


class Validator(Protocol):
    """Protocol for validators."""
    
    def validate(self, value: str) -> str:
        """Validate and return normalized value."""
        ...


class PhoneValidator:
    """Validates and normalizes phone numbers."""
    
    PHONE_PATTERN = re.compile(r'^\(\d{3}\)\s?\d{3}-\d{4}$')
    
    def validate(self, phone: str) -> str:
        """
        Validate phone number format.
        
        Args:
            phone: Phone number to validate
            
        Returns:
            Validated phone number
            
        Raises:
            InvalidPhoneFormatError: If phone format is invalid
        """
        if not self.PHONE_PATTERN.match(phone):
            raise InvalidPhoneFormatError(phone)
        return phone


class StoreNameValidator:
    """Validates and normalizes store names."""
    
    NAME_PATTERN = re.compile(r'^[A-Za-z0-9\s\'&.-]+$')
    
    def validate(self, name: str) -> str:
        """
        Validate and normalize store name.
        
        Args:
            name: Store name to validate
            
        Returns:
            Normalized store name (trimmed)
            
        Raises:
            InvalidStoreNameError: If name is invalid
        """
        if not name or not name.strip():
            raise InvalidStoreNameError(name, "Store name cannot be empty")
        
        normalized = name.strip()
        
        if not self.NAME_PATTERN.match(normalized):
            raise InvalidStoreNameError(
                name,
                "Use only letters, numbers, spaces, apostrophes, periods, ampersands, and hyphens"
            )
        
        return normalized

