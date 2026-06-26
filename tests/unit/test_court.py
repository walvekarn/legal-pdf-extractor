"""Unit tests for court type extractor."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from extractors.court import CourtExtractor


class TestCourtExtractor:
    """Tests for CourtExtractor class."""
    
    @pytest.fixture
    def extractor(self):
        return CourtExtractor()
    
    def test_superior_court(self, extractor):
        """Test Superior Court extraction."""
        text = "IN THE SUPERIOR COURT OF CALIFORNIA\nCOUNTY OF LOS ANGELES"
        result = extractor.extract(text, context={'state': 'California'})
        assert result.value == "Superior"
    
    def test_circuit_court(self, extractor):
        """Test Circuit Court extraction."""
        text = "IN THE CIRCUIT COURT OF THE TWENTIETH JUDICIAL CIRCUIT"
        result = extractor.extract(text, context={'state': 'Florida'})
        assert result.value == "Circuit"
    
    def test_district_court(self, extractor):
        """Test District Court extraction."""
        text = "IN THE DISTRICT COURT OF HARRIS COUNTY, TEXAS"
        result = extractor.extract(text, context={'state': 'Texas'})
        assert result.value == "District"
    
    def test_county_court(self, extractor):
        """Test County Court extraction."""
        text = "IN THE COUNTY COURT IN AND FOR MIAMI-DADE COUNTY"
        result = extractor.extract(text)
        assert result.value == "County"
    
    def test_justice_court(self, extractor):
        """Test Justice Court extraction."""
        text = "IN THE JUSTICE COURT OF MARICOPA COUNTY"
        result = extractor.extract(text)
        assert result.value == "Justice"
    
    def test_magistrate_court(self, extractor):
        """Test Magistrate Court extraction."""
        text = "IN THE MAGISTRATE COURT OF FULTON COUNTY"
        result = extractor.extract(text)
        assert result.value == "Magistrate"
    
    def test_small_claims(self, extractor):
        """Test Small Claims Court extraction."""
        text = "IN THE SMALL CLAIMS COURT\nCOUNTY OF SAN DIEGO"
        result = extractor.extract(text)
        assert result.value == "Small Claims"
    
    def test_general_sessions(self, extractor):
        """Test General Sessions Court extraction."""
        text = "IN THE GENERAL SESSIONS COURT OF DAVIDSON COUNTY"
        result = extractor.extract(text)
        assert result.value == "General Sessions"
    
    def test_common_pleas(self, extractor):
        """Test Common Pleas Court extraction."""
        text = "IN THE COURT OF COMMON PLEAS OF CUYAHOGA COUNTY"
        result = extractor.extract(text, context={'state': 'Ohio'})
        assert result.value == "Common Pleas"
    
    def test_civil_court(self, extractor):
        """Test Civil Court extraction."""
        text = "IN THE CIVIL COURT OF THE CITY OF NEW YORK"
        result = extractor.extract(text)
        assert result.value == "Civil"
    
    def test_supreme_court(self, extractor):
        """Test Supreme Court extraction (NY trial court)."""
        text = "IN THE SUPREME COURT OF THE STATE OF NEW YORK"
        result = extractor.extract(text, context={'state': 'New York'})
        assert result.value == "Supreme"
    
    def test_municipal_court(self, extractor):
        """Test Municipal Court extraction."""
        text = "IN THE MUNICIPAL COURT OF FRANKLIN COUNTY"
        result = extractor.extract(text)
        assert result.value == "Municipal"
    
    def test_empty_text(self, extractor):
        """Test empty text returns None."""
        result = extractor.extract("")
        assert result.value is None
    
    def test_no_court_type(self, extractor):
        """Test text without court type returns None."""
        text = "Some legal document\nPlaintiff vs Defendant"
        result = extractor.extract(text)
        assert result.value is None
    
    def test_field_name(self, extractor):
        """Test field name is correct."""
        text = "IN THE SUPERIOR COURT"
        result = extractor.extract(text)
        assert result.field_name == "court"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

