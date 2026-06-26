"""Unit tests for filing date extractor."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from extractors.filing_date import FilingDateExtractor


class TestFilingDateExtractor:
    """Tests for FilingDateExtractor class."""
    
    @pytest.fixture
    def extractor(self):
        return FilingDateExtractor()
    
    def test_efiled_stamp(self, extractor):
        """Test E-FILED stamp extraction."""
        text = "ELECTRONICALLY FILED\n10/15/2025 02:34:18 PM"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"
    
    def test_filed_stamp(self, extractor):
        """Test FILED stamp extraction."""
        text = "FILED\n10/15/2025"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"
    
    def test_filing_date_label(self, extractor):
        """Test Filing Date: label."""
        text = "Filing Date: 10/15/2025\nCourt information"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"
    
    def test_filing_datetime_label(self, extractor):
        """Test Filing Date/Time: label."""
        text = "Filing Date/Time: 10/15/2025 02:34:18 PM"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"
    
    def test_date_filed_label(self, extractor):
        """Test Date Filed: label."""
        text = "Date Filed: 10/15/2025\nCourt information"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"
    
    def test_dash_date_format(self, extractor):
        """Test MM-DD-YYYY format."""
        text = "FILED 10-15-2025\nCourt information"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"
    
    def test_month_name_format(self, extractor):
        """Test Month DD, YYYY format."""
        text = "Filed October 15, 2025\nCourt information"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"
    
    def test_rejects_service_date(self, extractor):
        """Test service dates are not extracted."""
        text = "FILED 10/15/2025\nService Date: 10/22/2025"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"  # Should get filing, not service
    
    def test_rejects_trial_date(self, extractor):
        """Test trial dates are not extracted."""
        text = "FILED 10/15/2025\nTrial Date: 01/15/2026"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"

    def test_rejects_executed_on_as_filing_date(self, extractor):
        """Test 'executed on' dates are not treated as filing dates (strict mode)."""
        text = "VERIFICATION\nThis Verification was executed on July 22, 2025 at Carlsbad, California."
        result = extractor.extract(text)
        assert result.value is None
    
    def test_empty_text(self, extractor):
        """Test empty text returns None."""
        result = extractor.extract("")
        assert result.value is None
    
    def test_field_name(self, extractor):
        """Test field name is correct."""
        text = "FILED 10/15/2025"
        result = extractor.extract(text)
        assert result.field_name == "filing_date"
    
    def test_normalize_single_digit(self, extractor):
        """Test single-digit dates are normalized."""
        text = "Filing Date: 1/5/2025"
        result = extractor.extract(text)
        assert result.value == "01/05/2025"
    
    def test_filed_in_office(self, extractor):
        """Test FILED IN OFFICE pattern."""
        text = "FILED IN OFFICE\nClerk of Courts\n10/15/2025"
        result = extractor.extract(text)
        assert result.value == "10/15/2025"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

