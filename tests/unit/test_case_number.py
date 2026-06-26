"""Unit tests for case number extractor."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from extractors.case_number import CaseNumberExtractor


class TestCaseNumberExtractor:
    """Tests for CaseNumberExtractor class."""
    
    @pytest.fixture
    def extractor(self):
        return CaseNumberExtractor()
    
    def test_case_no_label(self, extractor):
        """Test CASE NO.: label pattern."""
        text = "CASE NO.: 25STCV18234\nPlaintiff vs Defendant"
        result = extractor.extract(text)
        assert result.value == "25STCV18234"
    
    def test_case_number_label(self, extractor):
        """Test CASE NUMBER: label pattern."""
        text = "CASE NUMBER: 25-SC-011052\nPlaintiff vs Defendant"
        result = extractor.extract(text)
        assert result.value == "25-SC-011052"
    
    def test_docket_no_label(self, extractor):
        """Test DOCKET NO.: label pattern."""
        text = "DOCKET NO.: LACE139900\nPlaintiff vs Defendant"
        result = extractor.extract(text)
        assert result.value == "LACE139900"
    
    def test_file_no_label(self, extractor):
        """Test FILE NO.: label pattern."""
        text = "FILE NO.: 2025-012345-CC-05\nPlaintiff vs Defendant"
        result = extractor.extract(text)
        assert result.value == "2025-012345-CC-05"
    
    def test_cause_no_label(self, extractor):
        """Test CAUSE NO.: label pattern."""
        text = "CAUSE NO.: 2025-45678-CV\nPlaintiff vs Defendant"
        result = extractor.extract(text)
        assert result.value == "2025-45678-CV"
    
    def test_california_pattern(self, extractor):
        """Test California jurisdiction pattern."""
        text = "IN THE SUPERIOR COURT\n25STCV18234\nPlaintiff vs Defendant"
        result = extractor.extract(text, context={'state': 'California'})
        assert result.value == "25STCV18234"
    
    def test_florida_pattern(self, extractor):
        """Test Florida jurisdiction pattern."""
        text = "IN THE CIRCUIT COURT\n25-SC-011052\nPlaintiff vs Defendant"
        result = extractor.extract(text, context={'state': 'Florida'})
        assert result.value == "25-SC-011052"
    
    def test_iowa_pattern(self, extractor):
        """Test Iowa eFile pattern."""
        text = "DISTRICT COURT OF IOWA\nCase: LACE139900"
        result = extractor.extract(text, context={'state': 'Iowa'})
        assert "LACE139900" in result.value
    
    def test_michigan_pattern(self, extractor):
        """Test Michigan jurisdiction pattern."""
        text = "IN THE DISTRICT COURT\nCase No.: 25PO78026C"
        result = extractor.extract(text, context={'state': 'Michigan'})
        assert result.value == "25PO78026C"
    
    def test_rejects_phone_number(self, extractor):
        """Test phone numbers are rejected."""
        text = "CASE NO.: 555-123-4567\nCall us at this number"
        result = extractor.extract(text)
        # Should not extract the phone number
        assert result.value != "555-123-4567"
    
    def test_rejects_zip_code(self, extractor):
        """Test ZIP codes are rejected."""
        text = "Address: 12345\nSome City, ST"
        result = extractor.extract(text)
        assert result.value != "12345"
    
    def test_rejects_date(self, extractor):
        """Test dates are rejected as case numbers."""
        text = "Filed: 10/15/2025\nSome content"
        result = extractor.extract(text)
        assert result.value != "10/15/2025"
    
    def test_empty_text(self, extractor):
        """Test empty text returns None."""
        result = extractor.extract("")
        assert result.value is None
    
    def test_field_name(self, extractor):
        """Test field name is correct."""
        text = "CASE NO.: 25STCV18234"
        result = extractor.extract(text)
        assert result.field_name == "case_number"
    
    def test_uppercase_normalization(self, extractor):
        """Test case number is uppercased."""
        text = "Case No.: 25stcv18234"
        result = extractor.extract(text)
        assert result.value == "25STCV18234"

    def test_allows_dotted_suffix(self, extractor):
        """Case numbers sometimes include dotted suffixes like .00."""
        text = "CASE NO.: 13-DV-2025-900130.00\nDISTRICT COURT"
        result = extractor.extract(text)
        assert result.value == "13-DV-2025-900130.00"

    def test_allows_trailing_dash_suffix(self, extractor):
        """Some portals include a trailing dash segment like -00."""
        text = "Case Number: GV25027008-00\nFairfax County General District Court"
        result = extractor.extract(text)
        assert result.value == "GV25027008-00"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

