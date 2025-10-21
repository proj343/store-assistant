"""Tests for domain validators."""

import pytest

from store_assistant.domain.validators import PhoneValidator, StoreNameValidator
from store_assistant.domain.models import InvalidPhoneFormatError, InvalidStoreNameError


class TestPhoneValidator:
    """Tests for phone number validator."""
    
    def test_valid_phone_without_space(self):
        """Test valid phone format without space after area code."""
        validator = PhoneValidator()
        assert validator.validate("(123)456-7890") == "(123)456-7890"
    
    def test_valid_phone_with_space(self):
        """Test valid phone format with space after area code."""
        validator = PhoneValidator()
        assert validator.validate("(123) 456-7890") == "(123) 456-7890"
    
    def test_invalid_phone_no_parentheses(self):
        """Test invalid format without parentheses."""
        validator = PhoneValidator()
        with pytest.raises(InvalidPhoneFormatError):
            validator.validate("123-456-7890")
    
    def test_invalid_phone_plain_numbers(self):
        """Test invalid format with plain numbers."""
        validator = PhoneValidator()
        with pytest.raises(InvalidPhoneFormatError):
            validator.validate("1234567890")
    
    def test_invalid_phone_random_text(self):
        """Test invalid format with random text."""
        validator = PhoneValidator()
        with pytest.raises(InvalidPhoneFormatError):
            validator.validate("invalid")


class TestStoreNameValidator:
    """Tests for store name validator."""
    
    def test_valid_simple_name(self):
        """Test valid simple store name."""
        validator = StoreNameValidator()
        assert validator.validate("Test Store") == "Test Store"
    
    def test_valid_name_with_whitespace(self):
        """Test that validator trims whitespace."""
        validator = StoreNameValidator()
        assert validator.validate("  Test Store  ") == "Test Store"
    
    def test_valid_name_with_apostrophe(self):
        """Test valid name with apostrophe."""
        validator = StoreNameValidator()
        assert validator.validate("O'Reilly's") == "O'Reilly's"
    
    def test_valid_name_with_period(self):
        """Test valid name with period."""
        validator = StoreNameValidator()
        assert validator.validate("Store Inc.") == "Store Inc."
    
    def test_valid_name_with_hyphen(self):
        """Test valid name with hyphen."""
        validator = StoreNameValidator()
        assert validator.validate("Best-Buy") == "Best-Buy"
    
    def test_valid_name_with_ampersand(self):
        """Test valid name with ampersand."""
        validator = StoreNameValidator()
        assert validator.validate("Barnes & Noble") == "Barnes & Noble"
    
    def test_invalid_empty_name(self):
        """Test that empty name raises error."""
        validator = StoreNameValidator()
        with pytest.raises(InvalidStoreNameError):
            validator.validate("")
    
    def test_invalid_whitespace_only(self):
        """Test that whitespace-only name raises error."""
        validator = StoreNameValidator()
        with pytest.raises(InvalidStoreNameError):
            validator.validate("   ")
    
    def test_invalid_special_characters(self):
        """Test that invalid special characters raise error."""
        validator = StoreNameValidator()
        with pytest.raises(InvalidStoreNameError):
            validator.validate("Store@#$")

