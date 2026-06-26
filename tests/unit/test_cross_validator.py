"""Unit tests for cross_validator.py"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from validation.cross_validator import CrossValidator, ValidationResult, validate_extractions


class TestCrossValidator:
    """Tests for CrossValidator class."""
    
    @pytest.fixture
    def validator(self):
        return CrossValidator()
    
    def test_valid_extractions(self, validator):
        """Test fully valid extractions."""
        extractions = {
            'state': 'California',
            'county': 'Los Angeles',
            'court': 'Superior',
            'case_number': '25STCV18234',
            'filing_date': '10/15/2025',
            'defendant_name': 'John Smith',
            'amount': 5000.00
        }
        result = validator.validate(extractions)
        assert result.is_valid
        assert len(result.errors) == 0
    
    def test_invalid_county_for_state(self, validator):
        """Test warning for invalid county."""
        extractions = {
            'state': 'California',
            'county': 'Invalid County',
        }
        result = validator.validate(extractions)
        assert any('may not be valid' in w for w in result.warnings)
    
    def test_unusual_court_for_state(self, validator):
        """Test warning for unusual court type."""
        extractions = {
            'state': 'California',
            'court': 'General Sessions',  # Not typical for CA
        }
        result = validator.validate(extractions)
        assert any('unusual' in w.lower() for w in result.warnings)
    
    def test_louisiana_parish_warning(self, validator):
        """Test warning for Louisiana not using parish."""
        extractions = {
            'state': 'Louisiana',
            'county': 'Orleans County',  # Should be Orleans Parish
        }
        result = validator.validate(extractions)
        assert any('Parish' in w for w in result.warnings)
    
    def test_low_amount_warning(self, validator):
        """Test warning for unusually low amount."""
        extractions = {
            'amount': 50.00
        }
        result = validator.validate(extractions)
        assert any('low' in w.lower() for w in result.warnings)
    
    def test_high_amount_warning(self, validator):
        """Test warning for unusually high amount."""
        extractions = {
            'amount': 500000.00
        }
        result = validator.validate(extractions)
        assert any('high' in w.lower() for w in result.warnings)
    
    def test_future_date_error(self, validator):
        """Test error for future filing date."""
        extractions = {
            'filing_date': '12/31/2099'
        }
        result = validator.validate(extractions)
        assert not result.is_valid
        assert any('future' in e.lower() for e in result.errors)
    
    def test_old_date_error(self, validator):
        """Test error for very old filing date."""
        extractions = {
            'filing_date': '01/01/1990'
        }
        result = validator.validate(extractions)
        assert any('invalid' in e.lower() for e in result.errors)
    
    def test_suspicious_name_warning(self, validator):
        """Test warning for suspicious name."""
        extractions = {
            'defendant_name': 'Wells Fargo Bank'
        }
        result = validator.validate(extractions)
        assert any('bank' in w.lower() for w in result.warnings)
    
    def test_missing_fields_warning(self, validator):
        """Test warning for missing required fields."""
        extractions = {
            'state': 'California',
            # Missing most fields
        }
        result = validator.validate(extractions)
        assert any('missing' in w.lower() for w in result.warnings)
    
    def test_confidence_adjustment_applied(self, validator):
        """Test that confidence adjustments are applied."""
        extractions = {
            'amount': 50.00  # Very low - should get negative adjustment
        }
        result = validator.validate(extractions)
        assert 'amount' in result.confidence_adjustments
        assert result.confidence_adjustments['amount'] < 0


class TestValidationResult:
    """Tests for ValidationResult dataclass."""
    
    def test_add_warning(self):
        """Test adding warnings."""
        result = ValidationResult()
        result.add_warning("Test warning")
        assert "Test warning" in result.warnings
        assert result.is_valid  # Warnings don't invalidate
    
    def test_add_error(self):
        """Test adding errors."""
        result = ValidationResult()
        result.add_error("Test error")
        assert "Test error" in result.errors
        assert not result.is_valid  # Errors invalidate
    
    def test_adjust_confidence(self):
        """Test confidence adjustment."""
        result = ValidationResult()
        result.adjust_confidence('amount', -10)
        assert result.confidence_adjustments['amount'] == -10


class TestValidateExtractions:
    """Tests for convenience function."""
    
    def test_convenience_function(self):
        """Test validate_extractions convenience function."""
        extractions = {
            'state': 'California',
            'county': 'Los Angeles',
        }
        result = validate_extractions(extractions)
        assert isinstance(result, ValidationResult)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

