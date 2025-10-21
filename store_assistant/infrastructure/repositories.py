"""Repository implementations for data persistence."""

import json
from pathlib import Path
from typing import List, Optional, Protocol

from ..domain.models import Store, Summary, DuplicateStoreError


class StoreRepository(Protocol):
    """Protocol for store repository."""
    
    def save(self, store: Store) -> None:
        """Save a store."""
        ...
    
    def find_by_name(self, name: str) -> Optional[Store]:
        """Find a store by name (case-insensitive)."""
        ...
    
    def exists(self, name: str) -> bool:
        """Check if a store exists (case-insensitive)."""
        ...
    
    def list_all(self) -> List[Store]:
        """List all stores."""
        ...


class SummaryRepository(Protocol):
    """Protocol for summary repository."""
    
    def save(self, summary: Summary) -> None:
        """Save a summary."""
        ...
    
    def list_all(self) -> List[Summary]:
        """List all summaries."""
        ...


class JsonStoreRepository:
    """JSON file-based repository for stores and summaries."""
    
    def __init__(self, file_path: str):
        """
        Initialize repository.
        
        Args:
            file_path: Path to JSON database file
        """
        self.file_path = Path(file_path)
        self._ensure_file_exists()
    
    def _ensure_file_exists(self) -> None:
        """Ensure the database file exists with proper structure."""
        if not self.file_path.exists():
            self._write_data({"stores": [], "summaries": []})
    
    def _read_data(self) -> dict:
        """Read data from JSON file."""
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"stores": [], "summaries": []}
    
    def _write_data(self, data: dict) -> None:
        """Write data to JSON file."""
        with open(self.file_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def save_store(self, store: Store) -> None:
        """
        Save a store to the repository.
        
        Args:
            store: Store to save
            
        Raises:
            DuplicateStoreError: If store already exists
        """
        data = self._read_data()
        
        # Check for duplicates (case-insensitive)
        if any(s.get('name', '').lower() == store.name.lower() for s in data['stores']):
            raise DuplicateStoreError(store.name)
        
        data['stores'].append({
            "name": store.name,
            "phone": store.phone
        })
        
        self._write_data(data)
    
    def find_store_by_name(self, name: str) -> Optional[Store]:
        """
        Find a store by name (case-insensitive).
        
        Args:
            name: Store name to search for
            
        Returns:
            Store if found, None otherwise
        """
        data = self._read_data()
        
        store_data = next(
            (s for s in data['stores'] if s.get('name', '').lower() == name.lower()),
            None
        )
        
        if store_data:
            return Store(
                name=store_data['name'],
                phone=store_data['phone']
            )
        
        return None
    
    def store_exists(self, name: str) -> bool:
        """
        Check if a store exists (case-insensitive).
        
        Args:
            name: Store name to check
            
        Returns:
            True if store exists, False otherwise
        """
        return self.find_store_by_name(name) is not None
    
    def list_all_stores(self) -> List[Store]:
        """
        List all stores.
        
        Returns:
            List of all stores
        """
        data = self._read_data()
        return [
            Store(name=s['name'], phone=s['phone'])
            for s in data['stores']
        ]
    
    def save_summary(self, summary: Summary) -> None:
        """
        Save a conversation summary.
        
        Args:
            summary: Summary to save
        """
        data = self._read_data()
        data['summaries'].append(summary.to_dict())
        self._write_data(data)
    
    def list_all_summaries(self) -> List[Summary]:
        """
        List all summaries.
        
        Returns:
            List of all summaries
        """
        data = self._read_data()
        return [Summary.from_dict(s) for s in data['summaries']]

