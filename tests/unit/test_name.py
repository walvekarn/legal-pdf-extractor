"""Unit tests for name extractor."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from extractors.name import NameExtractor


class TestNameExtractor:
    """Tests for NameExtractor class."""
    
    @pytest.fixture
    def extractor(self):
        return NameExtractor()
    
    def test_vs_pattern(self, extractor):
        """Test vs. pattern extraction."""
        text = """WELLS FARGO BANK, N.A.,
                    Plaintiff,
vs.

MICHAEL ANTHONY RODRIGUEZ,
                    Defendant."""
        result = extractor.extract(text)
        assert "Michael" in result.value
        assert "Rodriguez" in result.value
    
    def test_defendant_label(self, extractor):
        """Test Defendant: label pattern."""
        text = "Plaintiff vs.\nDefendant: JOHN MICHAEL SMITH\nAddress:"
        result = extractor.extract(text)
        assert "John" in result.value
        assert "Smith" in result.value
    
    def test_last_first_conversion(self, extractor):
        """Test LAST, FIRST format conversion."""
        text = "Plaintiff vs.\nGONZALEZ-MORENO, ANA MARIA\nDefendant"
        result = extractor.extract(text)
        assert "Ana Maria" in result.value
        assert "Gonzalez-Moreno" in result.value or "Gonzalez" in result.value
    
    def test_suffix_preservation(self, extractor):
        """Test Jr., Sr., III, IV suffix preservation."""
        text = "Plaintiff vs.\nMURPHY, SEAN MICHAEL IV\nDefendant"
        result = extractor.extract(text)
        assert "IV" in result.value or "Iv" in result.value
    
    def test_hyphenated_name(self, extractor):
        """Test hyphenated names preserved."""
        text = "Plaintiff vs.\nMARIA JOSE GARCIA-LOPEZ\nDefendant"
        result = extractor.extract(text)
        assert "Garcia" in result.value
        assert "Lopez" in result.value or "lopez" in result.value.lower()
    
    def test_rejects_attorney_name(self, extractor):
        """Test attorney names are rejected."""
        text = "John Smith, Esq.\nAttorney for Plaintiff\nvs.\nJANE DOE, Defendant"
        result = extractor.extract(text)
        # Should extract Jane Doe, not John Smith
        assert "Esq" not in result.value
    
    def test_rejects_bank_name(self, extractor):
        """Test bank names are rejected."""
        text = "WELLS FARGO BANK, N.A. vs. JOHN SMITH, Defendant"
        result = extractor.extract(text)
        # Should not be Wells Fargo
        assert "Wells" not in result.value if result.value else True
    
    def test_empty_text(self, extractor):
        """Test empty text returns None."""
        result = extractor.extract("")
        assert result.value is None
    
    def test_field_name(self, extractor):
        """Test field name is correct."""
        text = "Plaintiff vs. JOHN SMITH, Defendant"
        result = extractor.extract(text)
        assert result.field_name == "defendant_name"
    
    def test_title_case_output(self, extractor):
        """Test output is title cased."""
        text = "Plaintiff vs.\nJOHN SMITH\nDefendant"
        result = extractor.extract(text)
        # Should have proper casing
        assert result.value == "John Smith"
    
    def test_apostrophe_name(self, extractor):
        """Test names with apostrophes."""
        text = "Plaintiff vs.\nSARAH O'BRIEN\nDefendant"
        result = extractor.extract(text)
        assert "O'Brien" in result.value or "O'brien" in result.value

    def test_strips_does_suffix(self, extractor):
        """Test 'Does' suffix is removed from defendant names."""
        text = "PLAINTIFF: WELLS FARGO BANK, N.A.\nDEFENDANT: RANDI MUEHLEN DOES 1 TO 10"
        result = extractor.extract(text)
        assert result.value == "Randi Muehlen"

    def test_rejects_document_title_pollution(self, extractor):
        """Avoid extracting strings like 'Complaint John Smith' as a name."""
        text = "COMPLAINT JOHN SMITH\nIN THE DISTRICT COURT"
        result = extractor.extract(text)
        assert result.value is None


class TestNameFormatting:
    """Tests specifically for name formatting logic."""
    
    @pytest.fixture
    def extractor(self):
        return NameExtractor()
    
    def test_format_simple_name(self, extractor):
        """Test simple first last formatting."""
        name = extractor._format_name("JOHN SMITH")
        assert name == "John Smith"
    
    def test_format_last_first(self, extractor):
        """Test LAST, FIRST formatting."""
        name = extractor._format_name("SMITH, JOHN")
        assert name == "John Smith"
    
    def test_format_last_first_middle(self, extractor):
        """Test LAST, FIRST MIDDLE formatting."""
        name = extractor._format_name("RODRIGUEZ, MICHAEL ANTHONY")
        assert name == "Michael Anthony Rodriguez"
    
    def test_format_with_suffix(self, extractor):
        """Test suffix handling."""
        name = extractor._format_name("MURPHY, SEAN JR")
        assert "Jr" in name
        assert "Sean" in name
        assert "Murphy" in name


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

