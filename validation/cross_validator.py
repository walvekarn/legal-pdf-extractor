"""
Cross-field validation for legal document extraction.

Validates consistency between extracted fields:
- Case number format matches state
- Court type is valid for state
- County is valid for state
- Amount is reasonable
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import re
from dataclasses import dataclass, field
from typing import Optional, Any

from config.state_maps import is_valid_county_for_state, uses_parish
from config.court_types import is_valid_court_for_state
from config.patterns import get_patterns_for_state


@dataclass
class ValidationResult:
    """Result of cross-field validation."""
    
    is_valid: bool = True
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    adjustments: dict[str, Any] = field(default_factory=dict)
    confidence_adjustments: dict[str, float] = field(default_factory=dict)
    
    def add_warning(self, message: str):
        """Add a warning message."""
        self.warnings.append(message)
    
    def add_error(self, message: str):
        """Add an error and mark as invalid."""
        self.errors.append(message)
        self.is_valid = False
    
    def adjust_confidence(self, field: str, adjustment: float):
        """Adjust confidence for a field (positive or negative)."""
        self.confidence_adjustments[field] = adjustment


class CrossValidator:
    """
    Validates consistency between extracted fields.
    
    Runs multiple validation checks and returns aggregated results.
    """
    
    def validate(self, extractions: dict[str, Any]) -> ValidationResult:
        """
        Validate all extracted fields for consistency.
        
        Args:
            extractions: Dict of field_name -> extracted_value
            
        Returns:
            ValidationResult with warnings, errors, and adjustments
        """
        result = ValidationResult()
        
        # Get extracted values
        state = extractions.get('state')
        county = extractions.get('county')
        court = extractions.get('court')
        case_number = extractions.get('case_number')
        amount = extractions.get('amount')
        filing_date = extractions.get('filing_date')
        defendant_name = extractions.get('defendant_name')
        
        # Run validation checks
        self._validate_county_state(county, state, result)
        self._validate_court_state(court, state, result)
        self._validate_case_number_state(case_number, state, result)
        self._validate_amount(amount, result)
        self._validate_date(filing_date, result)
        self._validate_name(defendant_name, result)
        self._validate_completeness(extractions, result)
        
        return result
    
    def _validate_county_state(self, county: Optional[str], state: Optional[str],
                               result: ValidationResult):
        """Validate county is valid for state."""
        if not county or not state:
            return
        
        # Check if state uses parishes
        if uses_parish(state) and 'parish' not in county.lower():
            result.add_warning(f"Louisiana uses 'Parish' not 'County' - got '{county}'")
        
        # Validate county exists in state
        if not is_valid_county_for_state(county, state):
            result.add_warning(f"County '{county}' may not be valid for {state}")
            result.adjust_confidence('county', -10)
    
    def _validate_court_state(self, court: Optional[str], state: Optional[str],
                              result: ValidationResult):
        """Validate court type is valid for state."""
        if not court or not state:
            return
        
        if not is_valid_court_for_state(court, state):
            result.add_warning(f"Court type '{court}' is unusual for {state}")
            result.adjust_confidence('court', -5)
    
    def _validate_case_number_state(self, case_number: Optional[str], 
                                     state: Optional[str],
                                     result: ValidationResult):
        """Validate case number format matches state patterns."""
        if not case_number or not state:
            return
        
        patterns = get_patterns_for_state(state)
        if not patterns:
            return  # No patterns to validate against
        
        # Check if case number matches any state pattern
        matches_pattern = False
        for pattern in patterns:
            if re.search(pattern, case_number, re.IGNORECASE):
                matches_pattern = True
                result.adjust_confidence('case_number', 10)  # Bonus for matching
                break
        
        if not matches_pattern:
            result.add_warning(f"Case number '{case_number}' may not match typical {state} format")
            result.adjust_confidence('case_number', -5)
    
    def _validate_amount(self, amount: Optional[float], result: ValidationResult):
        """Validate amount is reasonable."""
        if amount is None:
            return
        
        # Very low amounts
        if amount < 100:
            result.add_warning(f"Amount ${amount:,.2f} is unusually low for a collection case")
            result.adjust_confidence('amount', -15)
        
        # Very high amounts
        if amount > 100_000:
            result.add_warning(f"Amount ${amount:,.2f} is unusually high - verify")
            result.adjust_confidence('amount', -5)
        
        # Suspiciously round amounts that might be placeholders
        if amount in [10000, 25000, 50000, 100000]:
            result.add_warning(f"Amount ${amount:,.2f} is a round number - verify")
    
    def _validate_date(self, filing_date: Optional[str], result: ValidationResult):
        """Validate filing date is reasonable."""
        if not filing_date:
            return
        
        # Parse date
        try:
            match = re.match(r'(\d{2})/(\d{2})/(\d{4})', filing_date)
            if match:
                month, day, year = map(int, match.groups())
                
                # Check year range
                from datetime import datetime
                current_year = datetime.now().year
                
                if year < 2000:
                    result.add_error(f"Filing date {filing_date} has invalid year")
                elif year > current_year:
                    result.add_error(f"Filing date {filing_date} is in the future")
        except (ValueError, AttributeError):
            result.add_error(f"Filing date {filing_date} has invalid format")
    
    def _validate_name(self, name: Optional[str], result: ValidationResult):
        """Validate defendant name is reasonable."""
        if not name:
            return
        
        # Check for common extraction errors
        problem_indicators = [
            ('plaintiff', "Name may be plaintiff instead of defendant"),
            ('wells fargo', "Name may be bank instead of defendant"),
            ('esq', "Name may be attorney instead of defendant"),
            ('court', "Name may include court name"),
            ('county', "Name may include county name"),
        ]
        
        name_lower = name.lower()
        for indicator, message in problem_indicators:
            if indicator in name_lower:
                result.add_warning(message)
                result.adjust_confidence('defendant_name', -20)
                break
        
        # Check name length
        if len(name) < 5:
            result.add_warning("Defendant name is very short")
            result.adjust_confidence('defendant_name', -10)
        
        if len(name) > 50:
            result.add_warning("Defendant name is very long")
            result.adjust_confidence('defendant_name', -5)
    
    def _validate_completeness(self, extractions: dict[str, Any], 
                               result: ValidationResult):
        """Check that all required fields are extracted."""
        required_fields = ['case_number', 'state', 'filing_date', 'defendant_name', 'amount']
        
        missing = []
        for field in required_fields:
            if extractions.get(field) is None:
                missing.append(field)
        
        if missing:
            result.add_warning(f"Missing fields: {', '.join(missing)}")


def validate_extractions(extractions: dict[str, Any]) -> ValidationResult:
    """
    Convenience function to validate extractions.
    
    Args:
        extractions: Dict of field_name -> extracted_value
        
    Returns:
        ValidationResult
    """
    validator = CrossValidator()
    return validator.validate(extractions)

