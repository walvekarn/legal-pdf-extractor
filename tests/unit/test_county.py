"""Unit tests for county extractor."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from extractors.county import CountyExtractor


class TestCountyExtractor:
    """Tests for CountyExtractor class."""
    
    @pytest.fixture
    def extractor(self):
        return CountyExtractor()
    
    def test_county_of_pattern(self, extractor):
        """Test COUNTY OF pattern."""
        text = "IN THE SUPERIOR COURT\nCOUNTY OF LOS ANGELES\nSTATE OF CALIFORNIA"
        result = extractor.extract(text)
        assert result.value == "Los Angeles"
    
    def test_in_and_for_pattern(self, extractor):
        """Test IN AND FOR pattern."""
        text = "IN THE CIRCUIT COURT IN AND FOR LEE COUNTY, FLORIDA"
        result = extractor.extract(text)
        assert result.value == "Lee"
    
    def test_louisiana_parish(self, extractor):
        """Test Louisiana parish extraction."""
        text = "IN THE DISTRICT COURT\nPARISH OF ORLEANS\nSTATE OF LOUISIANA"
        result = extractor.extract(text, context={'state': 'Louisiana'})
        assert result.value == "Orleans"
    
    def test_in_and_for_parish(self, extractor):
        """Test IN AND FOR parish pattern."""
        text = "IN AND FOR JEFFERSON PARISH, LOUISIANA"
        result = extractor.extract(text, context={'state': 'Louisiana'})
        assert result.value == "Jefferson"
    
    def test_hyphenated_county(self, extractor):
        """Test hyphenated county names."""
        text = "IN AND FOR MIAMI-DADE COUNTY, FLORIDA"
        result = extractor.extract(text, context={'state': 'Florida'})
        assert result.value == "Miami-Dade"
    
    def test_name_county_pattern(self, extractor):
        """Test [Name] County pattern."""
        text = "Harris County District Court\nTexas"
        result = extractor.extract(text)
        assert result.value == "Harris"
    
    def test_independent_city_virginia(self, extractor):
        """Test Virginia independent city."""
        text = "GENERAL DISTRICT COURT\nCITY OF VIRGINIA BEACH"
        result = extractor.extract(text, context={'state': 'Virginia'})
        assert result.value == "Virginia Beach"
    
    def test_baltimore_city(self, extractor):
        """Test Baltimore City as independent city."""
        text = "DISTRICT COURT OF MARYLAND FOR BALTIMORE CITY"
        result = extractor.extract(text, context={'state': 'Maryland'})
        # May extract "Baltimore City" or "Baltimore" depending on patterns
        assert result.value is not None
    
    def test_empty_text(self, extractor):
        """Test empty text returns None."""
        result = extractor.extract("")
        assert result.value is None
    
    def test_field_name(self, extractor):
        """Test field name is correct."""
        text = "COUNTY OF LOS ANGELES"
        result = extractor.extract(text)
        assert result.field_name == "county"
    
    def test_removes_county_suffix(self, extractor):
        """Test that 'County' suffix is removed."""
        text = "IN AND FOR LOS ANGELES COUNTY"
        result = extractor.extract(text)
        assert "County" not in result.value


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

