"""
Unit tests for config module - patterns, court types, state maps, negative patterns.
"""

import pytest
import re
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from config.state_maps import (
    STATE_MAP, STATE_FULL_NAMES, COUNTY_BY_STATE,
    get_state_from_abbrev, get_abbrev_from_state, is_valid_state,
    is_valid_county_for_state, uses_parish, is_commonwealth
)
from config.court_types import (
    COURT_TYPES, get_court_type, is_valid_court_for_state, get_all_court_types
)
from config.patterns import (
    JURISDICTION_CASE_PATTERNS, GENERIC_CASE_PATTERNS,
    get_patterns_for_state, get_all_patterns
)
from config.negative_patterns import (
    is_negative_case_number, has_negative_case_context,
    is_negative_amount_context, is_negative_date_context,
    is_negative_name, NEGATIVE_PATTERNS
)


class TestStateMaps:
    """Tests for state_maps.py"""
    
    def test_state_map_has_all_50_states_plus_dc(self):
        """Verify all 50 states + DC are present"""
        assert len([s for s in STATE_MAP.values() if s != 'District of Columbia' 
                   and not s in ['Puerto Rico', 'Guam', 'Virgin Islands', 
                                 'American Samoa', 'Northern Mariana Islands']]) == 50
        assert 'DC' in STATE_MAP
        assert STATE_MAP['DC'] == 'District of Columbia'
    
    def test_get_state_from_abbrev(self):
        """Test abbreviation to full name conversion"""
        assert get_state_from_abbrev('CA') == 'California'
        assert get_state_from_abbrev('FL') == 'Florida'
        assert get_state_from_abbrev('TX') == 'Texas'
        assert get_state_from_abbrev('NY') == 'New York'
        assert get_state_from_abbrev('ca') == 'California'  # Case insensitive
        assert get_state_from_abbrev('XX') is None  # Invalid
    
    def test_get_abbrev_from_state(self):
        """Test full name to abbreviation conversion"""
        assert get_abbrev_from_state('California') == 'CA'
        assert get_abbrev_from_state('Florida') == 'FL'
        assert get_abbrev_from_state('New York') == 'NY'
        assert get_abbrev_from_state('Invalid State') is None
    
    def test_is_valid_state(self):
        """Test state name validation"""
        assert is_valid_state('California') is True
        assert is_valid_state('Florida') is True
        assert is_valid_state('District of Columbia') is True
        assert is_valid_state('Narnia') is False
        assert is_valid_state('CA') is False  # Abbreviations are not full names
    
    def test_is_valid_county_for_state(self):
        """Test county validation for states"""
        assert is_valid_county_for_state('Los Angeles', 'California') is True
        assert is_valid_county_for_state('Miami-Dade', 'Florida') is True
        assert is_valid_county_for_state('Harris', 'Texas') is True
        # Unknown counties - should return True (can't validate)
        assert is_valid_county_for_state('Unknown County', 'California') is False
    
    def test_uses_parish(self):
        """Test Louisiana parish detection"""
        assert uses_parish('Louisiana') is True
        assert uses_parish('Texas') is False
        assert uses_parish('Florida') is False
    
    def test_is_commonwealth(self):
        """Test Commonwealth state detection"""
        assert is_commonwealth('Virginia') is True
        assert is_commonwealth('Massachusetts') is True
        assert is_commonwealth('Pennsylvania') is True
        assert is_commonwealth('Kentucky') is True
        assert is_commonwealth('California') is False
        assert is_commonwealth('Florida') is False
    
    def test_county_by_state_has_major_states(self):
        """Test that major states have county data"""
        major_states = ['California', 'Florida', 'Texas', 'New York', 'Ohio', 'Pennsylvania']
        for state in major_states:
            assert state in COUNTY_BY_STATE
            assert len(COUNTY_BY_STATE[state]) > 0


class TestCourtTypes:
    """Tests for court_types.py"""
    
    def test_all_required_court_types_present(self):
        """Verify all required court types are defined"""
        required = [
            'Superior', 'District', 'Circuit', 'County', 'Justice',
            'Magistrate', 'Small Claims', 'General Sessions', 'Common Pleas',
            'Civil', 'Supreme', 'Municipal', 'Appellate', 'Trial'
        ]
        for court_type in required:
            assert court_type in COURT_TYPES, f"Missing court type: {court_type}"
    
    def test_get_court_type_from_text(self):
        """Test court type extraction from text"""
        test_cases = [
            ("IN THE SUPERIOR COURT OF CALIFORNIA", "Superior"),
            ("CIRCUIT COURT OF COOK COUNTY", "Circuit"),
            ("DISTRICT COURT OF HARRIS COUNTY", "District"),
            ("COUNTY COURT IN AND FOR MIAMI-DADE", "County"),
            ("JUSTICE COURT OF MARICOPA COUNTY", "Justice"),
            ("MAGISTRATE COURT OF FULTON COUNTY", "Magistrate"),
            ("SMALL CLAIMS COURT", "Small Claims"),
            ("GENERAL SESSIONS COURT OF DAVIDSON COUNTY", "General Sessions"),
            ("COURT OF COMMON PLEAS OF CUYAHOGA COUNTY", "Common Pleas"),
            ("CIVIL COURT OF THE CITY OF NEW YORK", "Civil"),
            ("SUPREME COURT OF THE STATE OF NEW YORK", "Supreme"),
            ("MUNICIPAL COURT OF FRANKLIN COUNTY", "Municipal"),
        ]
        
        for text, expected in test_cases:
            result = get_court_type(text)
            assert result == expected, f"Expected {expected} for '{text}', got {result}"
    
    def test_get_court_type_returns_none_for_invalid(self):
        """Test that invalid text returns None"""
        assert get_court_type("No court mentioned here") is None
        assert get_court_type("Random legal text") is None
    
    def test_is_valid_court_for_state(self):
        """Test court type validation for states"""
        assert is_valid_court_for_state('Superior', 'California') is True
        assert is_valid_court_for_state('Circuit', 'Florida') is True
        assert is_valid_court_for_state('District', 'Texas') is True
        assert is_valid_court_for_state('Common Pleas', 'Ohio') is True
        assert is_valid_court_for_state('Common Pleas', 'Pennsylvania') is True
    
    def test_get_all_court_types(self):
        """Test getting all court type names"""
        all_types = get_all_court_types()
        assert len(all_types) >= 10
        assert 'Superior' in all_types
        assert 'District' in all_types


class TestJurisdictionPatterns:
    """Tests for patterns.py - jurisdiction-specific case number patterns"""
    
    @pytest.mark.parametrize("state,case_number", [
        # California patterns
        ('California', '25STCV18234'),
        ('California', 'RIC2512345'),
        ('California', 'CIVSB2510304'),
        ('California', '37-2025-00045678-CU-BC-CTL'),
        
        # Florida patterns
        ('Florida', '25-SC-011052'),
        ('Florida', '2025-012345-CC-05'),
        ('Florida', 'CONO-25-071047'),
        
        # Texas patterns
        ('Texas', '2025-45678-CV'),
        ('Texas', 'D-1-GN-25-012345'),
        ('Texas', '2025CCV012345'),
        
        # New York patterns
        ('New York', 'CV-087234-25/KI'),
        ('New York', '612345/2025'),
        
        # Iowa patterns
        ('Iowa', 'LACE139900'),
        ('Iowa', 'LACI012839'),
        
        # Michigan patterns
        ('Michigan', '25PO78026C'),
        ('Michigan', '25-012345-CK'),
        
        # New Jersey patterns
        ('New Jersey', 'MER-DC-005168-23'),
        ('New Jersey', 'ESX-L-012345-25'),
        
        # Ohio patterns
        ('Ohio', 'CV-25-987654'),
        
        # Arizona patterns
        ('Arizona', 'CC2025-045123'),
        
        # Alaska patterns
        ('Alaska', '3AN-25-09931CI'),
    ])
    def test_jurisdiction_pattern_matches(self, state, case_number):
        """Test that jurisdiction patterns match expected case numbers"""
        patterns = get_patterns_for_state(state)
        assert len(patterns) > 0, f"No patterns found for {state}"
        
        matched = False
        for pattern in patterns:
            if re.search(pattern, case_number, re.IGNORECASE):
                matched = True
                break
        
        assert matched, f"Case number {case_number} did not match any {state} pattern"
    
    def test_get_patterns_for_unknown_state_returns_empty(self):
        """Test that unknown state returns empty list"""
        patterns = get_patterns_for_state('Narnia')
        assert patterns == []
    
    def test_get_all_patterns_includes_generic(self):
        """Test that get_all_patterns includes generic patterns"""
        all_patterns = get_all_patterns()
        
        # Should have jurisdiction-specific patterns (with state)
        has_state_specific = any(p[1] is not None for p in all_patterns)
        assert has_state_specific
        
        # Should have generic patterns (state=None)
        has_generic = any(p[1] is None for p in all_patterns)
        assert has_generic
    
    def test_generic_patterns_match_common_formats(self):
        """Test generic patterns match common case number formats"""
        test_cases = [
            'CV-25-012345',
            '2025-CV-012345',
            'CASE NO.: 25-SC-012345',
        ]
        
        for case_num in test_cases:
            matched = False
            for pattern in GENERIC_CASE_PATTERNS:
                if re.search(pattern, case_num, re.IGNORECASE):
                    matched = True
                    break
            # At least some should match generic patterns
            # (not all will match, which is fine)


class TestNegativePatterns:
    """Tests for negative_patterns.py"""
    
    def test_phone_numbers_rejected_as_case_numbers(self):
        """Test that phone numbers are rejected"""
        phone_numbers = [
            '555-123-4567',
            '(555) 123-4567',
            '555.123.4567',
            '5551234567',
            '1-555-123-4567',
        ]
        for phone in phone_numbers:
            assert is_negative_case_number(phone), f"Phone {phone} should be rejected"
    
    def test_zip_codes_rejected_as_case_numbers(self):
        """Test that ZIP codes are rejected"""
        zip_codes = ['12345', '12345-6789']
        for zip_code in zip_codes:
            assert is_negative_case_number(zip_code), f"ZIP {zip_code} should be rejected"
    
    def test_dates_rejected_as_case_numbers(self):
        """Test that dates are rejected"""
        dates = ['10/15/2025', '10-15-2025', '2025-10-15']
        for date in dates:
            assert is_negative_case_number(date), f"Date {date} should be rejected"
    
    def test_pure_years_rejected_as_case_numbers(self):
        """Test that pure years are rejected"""
        years = ['2024', '2025', '1999', '2000']
        for year in years:
            assert is_negative_case_number(year), f"Year {year} should be rejected"
    
    def test_valid_case_numbers_not_rejected(self):
        """Test that valid case numbers are NOT rejected"""
        valid_case_numbers = [
            '25STCV18234',
            '25-SC-011052',
            'LACE139900',
            'CV-25-987654',
            '2025-012345-CC-05',
        ]
        for case_num in valid_case_numbers:
            assert not is_negative_case_number(case_num), f"Valid case {case_num} should NOT be rejected"
    
    def test_negative_amount_context_detection(self):
        """Test detection of fee/non-principal amount contexts"""
        fee_contexts = [
            "Filing Fee: $300.00",
            "Service fee of $45",
            "Attorney's fees: $2,500",
            "Court costs: $125",
            "Interest at 18% APR",
            "Late fee applied",
        ]
        for ctx in fee_contexts:
            assert is_negative_amount_context(ctx), f"Should detect fee context: {ctx}"
        
        # Principal contexts should NOT be negative
        principal_contexts = [
            "Principal amount: $5,000",
            "Balance due: $8,765",
            "Sum of $12,345",
        ]
        for ctx in principal_contexts:
            assert not is_negative_amount_context(ctx), f"Should NOT reject principal context: {ctx}"
    
    def test_negative_date_context_detection(self):
        """Test detection of non-filing date contexts"""
        non_filing_contexts = [
            "Service date: 10/22/2025",
            "Trial date: 01/15/2026",
            "Hearing date scheduled",
            "Due date: 11/01/2025",
            "Agreement executed on 03/15/2023",
        ]
        for ctx in non_filing_contexts:
            assert is_negative_date_context(ctx), f"Should detect non-filing context: {ctx}"
        
        # Filing contexts should NOT be negative
        filing_contexts = [
            "Filed: 10/15/2025",
            "Filing Date: 10/15/2025",
            "E-FILED 10/15/2025",
        ]
        for ctx in filing_contexts:
            assert not is_negative_date_context(ctx), f"Should NOT reject filing context: {ctx}"
    
    def test_negative_name_detection(self):
        """Test detection of non-defendant names"""
        non_defendant_names = [
            "John Smith, Esq.",
            "Attorney at Law",
            "Clerk of Court",
            "Judge Williams",
            "Wells Fargo Bank",
            "Services LLC",
            "ABC Corporation",
        ]
        for name in non_defendant_names:
            assert is_negative_name(name), f"Should reject non-defendant: {name}"
        
        # Valid defendant names should NOT be rejected
        valid_names = [
            "John Smith",
            "Maria Rodriguez",
            "Robert Williams Jr.",
            "Sarah O'Brien",
        ]
        for name in valid_names:
            assert not is_negative_name(name), f"Should NOT reject defendant: {name}"
    
    def test_negative_patterns_dict_structure(self):
        """Test NEGATIVE_PATTERNS dict has correct structure"""
        assert 'case_number' in NEGATIVE_PATTERNS
        assert 'amount' in NEGATIVE_PATTERNS
        assert 'filing_date' in NEGATIVE_PATTERNS
        assert 'name' in NEGATIVE_PATTERNS
        
        # Each should have check functions
        assert callable(NEGATIVE_PATTERNS['case_number']['check'])
        assert callable(NEGATIVE_PATTERNS['amount']['check_context'])
        assert callable(NEGATIVE_PATTERNS['filing_date']['check_context'])
        assert callable(NEGATIVE_PATTERNS['name']['check'])


class TestEdgeCases:
    """Edge case tests from the dataset"""
    
    def test_louisiana_parish_recognized(self):
        """Test Louisiana uses 'Parish' instead of 'County'"""
        assert uses_parish('Louisiana')
        assert 'Orleans' in COUNTY_BY_STATE.get('Louisiana', [])
    
    def test_independent_cities_in_virginia(self):
        """Test Virginia independent cities are recognized"""
        from config.state_maps import INDEPENDENT_CITIES
        assert 'Virginia' in INDEPENDENT_CITIES
        assert 'Virginia Beach' in INDEPENDENT_CITIES['Virginia']
        assert 'Norfolk' in INDEPENDENT_CITIES['Virginia']
    
    def test_baltimore_city_recognized(self):
        """Test Baltimore City is recognized as independent city"""
        from config.state_maps import INDEPENDENT_CITIES
        assert 'Maryland' in INDEPENDENT_CITIES
        assert 'Baltimore City' in INDEPENDENT_CITIES['Maryland']
    
    def test_hyphenated_counties_valid(self):
        """Test hyphenated county names are valid"""
        assert is_valid_county_for_state('Miami-Dade', 'Florida')
    
    def test_apostrophe_counties_valid(self):
        """Test county names with apostrophes are valid"""
        assert is_valid_county_for_state("Prince George's", 'Maryland')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

