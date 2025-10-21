"""Business logic services."""

from typing import Optional

from ..domain.models import (
    Store,
    Summary,
    StoreNotFoundError,
)
from ..domain.validators import PhoneValidator, StoreNameValidator
from ..infrastructure.repositories import JsonStoreRepository
from ..infrastructure.logging import TraceLogger


class StoreService:
    """Service for store management business logic."""
    
    def __init__(
        self,
        repository: JsonStoreRepository,
        logger: TraceLogger,
        phone_validator: Optional[PhoneValidator] = None,
        name_validator: Optional[StoreNameValidator] = None,
    ):
        """
        Initialize store service.
        
        Args:
            repository: Store repository
            logger: Trace logger
            phone_validator: Optional phone validator (creates default if None)
            name_validator: Optional name validator (creates default if None)
        """
        self.repository = repository
        self.logger = logger
        self.phone_validator = phone_validator or PhoneValidator()
        self.name_validator = name_validator or StoreNameValidator()
    
    def create_store(self, name: str, phone: str) -> Store:
        """
        Create and save a new store.
        
        Args:
            name: Store name
            phone: Store phone number
            
        Returns:
            Created store
            
        Raises:
            InvalidStoreNameError: If store name is invalid
            InvalidPhoneFormatError: If phone format is invalid
            DuplicateStoreError: If store already exists
        """
        validated_name = self.name_validator.validate(name)
        validated_phone = self.phone_validator.validate(phone)
        
        store = Store(name=validated_name, phone=validated_phone)
        self.repository.save_store(store)
        
        self.logger.log(f"Store created: {store.name} with phone {store.phone}")
        
        return store
    
    def get_store(self, name: str) -> Store:
        """
        Retrieve a store by name.
        
        Args:
            name: Store name to search for
            
        Returns:
            Store if found
            
        Raises:
            StoreNotFoundError: If store doesn't exist
        """
        store = self.repository.find_store_by_name(name)
        
        if not store:
            self.logger.log(f"Store not found: {name}")
            raise StoreNotFoundError(name)
        
        self.logger.log(f"Store retrieved: {store.name}")
        return store
    
    def store_exists(self, name: str) -> bool:
        """
        Check if a store exists.
        
        Args:
            name: Store name to check
            
        Returns:
            True if store exists, False otherwise
        """
        return self.repository.store_exists(name)


class SummaryService:
    """Service for conversation summary management."""
    
    def __init__(self, repository: JsonStoreRepository, logger: TraceLogger):
        """
        Initialize summary service.
        
        Args:
            repository: Store repository (handles summaries too)
            logger: Trace logger
        """
        self.repository = repository
        self.logger = logger
    
    def save_summary(self, content: str) -> Summary:
        """
        Create and save a conversation summary.
        
        Args:
            content: Summary content
            
        Returns:
            Created summary
        """
        summary = Summary.create(content)
        self.repository.save_summary(summary)
        
        self.logger.log(f"Summary saved at {summary.timestamp.isoformat()}")
        
        return summary

