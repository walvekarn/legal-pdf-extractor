"""Unit tests for state extractor."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from extractors.state import StateExtractor


CALIFORNIA_DOC = """ELECTRONICALLY FILED
Superior Court of California
County of Los Angeles
10/15/2025 02:34:18 PM

CASE NO.: 25STCV18234

WELLS FARGO BANK, N.A.,
                    Plaintiff,
vs.
MICHAEL ANTHONY RODRIGUEZ,
                    Defendant.
"""

FLORIDA_DOC = """IN THE CIRCUIT COURT OF THE TWENTIETH JUDICIAL CIRCUIT
IN AND FOR LEE COUNTY, FLORIDA
CIVIL ACTION

CASE NO.: 25-SC-011052

WELLS FARGO BANK, N.A.,
            Plaintiff(s),
vs.
GLORIA VASQUEZ,
            Defendant(s).
"""

VIRGINIA_DOC = """COMMONWEALTH OF VIRGINIA
GENERAL DISTRICT COURT
CITY OF VIRGINIA BEACH

GV25012345

PLAINTIFF vs DEFENDANT
"""

TEXAS_DOC = """IN THE DISTRICT COURT OF HARRIS COUNTY, TEXAS
219TH JUDICIAL DISTRICT

CAUSE NO.: 2025-45678-CV

PLAINTIFF
VS.
DEFENDANT
"""


class TestStateExtractor:
    """Tests for StateExtractor class."""
    
    @pytest.fixture
    def extractor(self):
        return StateExtractor()
    
    def test_extract_california(self, extractor):
        """Test California extraction."""
        result = extractor.extract(CALIFORNIA_DOC)
        assert result.value == "California"
        assert result.confidence_level in ["HIGH", "MEDIUM"]
    
    def test_extract_florida(self, extractor):
        """Test Florida extraction."""
        result = extractor.extract(FLORIDA_DOC)
        assert result.value == "Florida"
        assert result.confidence_level in ["HIGH", "MEDIUM"]
    
    def test_extract_virginia_commonwealth(self, extractor):
        """Test Virginia extraction from COMMONWEALTH pattern."""
        result = extractor.extract(VIRGINIA_DOC)
        assert result.value == "Virginia"
    
    def test_extract_texas(self, extractor):
        """Test Texas extraction."""
        result = extractor.extract(TEXAS_DOC)
        assert result.value == "Texas"
    
    def test_extract_from_state_of_pattern(self, extractor):
        """Test STATE OF pattern."""
        text = "IN THE DISTRICT COURT OF THE STATE OF NEVADA"
        result = extractor.extract(text)
        assert result.value == "Nevada"
    
    def test_extract_abbreviation_fallback(self, extractor):
        """Test abbreviation extraction as fallback."""
        text = "SUPERIOR COURT CA\nLos Angeles County"
        result = extractor.extract(text)
        assert result.value == "California"
    
    def test_empty_text_returns_none(self, extractor):
        """Test empty text returns None."""
        result = extractor.extract("")
        assert result.value is None
    
    def test_no_state_returns_none(self, extractor):
        """Test text without state returns None."""
        text = "THE COURT\nPlaintiff vs Defendant"
        result = extractor.extract(text)
        assert result.value is None
    
    def test_field_name(self, extractor):
        """Test field name is correct."""
        result = extractor.extract(CALIFORNIA_DOC)
        assert result.field_name == "state"
    
    def test_candidates_populated(self, extractor):
        """Test that candidates are populated."""
        result = extractor.extract(CALIFORNIA_DOC)
        assert len(result.candidates) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

