"""
Unit tests for preprocessing/normalizer.py
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from preprocessing.normalizer import (
    normalize_whitespace, clean_ocr_artifacts, normalize_legal_text,
    normalize_currency, normalize_dates, normalize_text,
    extract_text_blocks, find_position, get_context_window
)


class TestNormalizeWhitespace:
    """Tests for whitespace normalization."""
    
    def test_collapse_multiple_spaces(self):
        """Test multiple spaces become single space."""
        text = "hello    world"
        assert normalize_whitespace(text) == "hello world"
    
    def test_collapse_tabs(self):
        """Test tabs become spaces."""
        text = "hello\t\tworld"
        assert normalize_whitespace(text) == "hello world"
    
    def test_preserve_single_newlines(self):
        """Test single newlines are preserved."""
        text = "line1\nline2"
        assert normalize_whitespace(text) == "line1\nline2"
    
    def test_collapse_multiple_newlines(self):
        """Test 3+ newlines become double newline."""
        text = "para1\n\n\n\npara2"
        assert normalize_whitespace(text) == "para1\n\npara2"
    
    def test_strip_line_whitespace(self):
        """Test leading/trailing whitespace stripped from lines."""
        text = "  hello  \n  world  "
        assert normalize_whitespace(text) == "hello\nworld"


class TestCleanOcrArtifacts:
    """Tests for OCR artifact cleaning."""
    
    def test_fix_case_no_with_zero(self):
        """Test CASE N0 -> CASE NO."""
        text = "CASE N0.: 12345"
        result = clean_ocr_artifacts(text)
        assert "CASE NO." in result
    
    def test_fix_filed_misspellings(self):
        """Test common FILED misspellings."""
        assert "FILED" in clean_ocr_artifacts("FllED 10/15/2025")
        assert "FILED" in clean_ocr_artifacts("FlLED 10/15/2025")
        assert "FILED" in clean_ocr_artifacts("FILEO 10/15/2025")
    
    def test_fix_county_misspelling(self):
        """Test COUNTY misspelling."""
        assert "COUNTY" in clean_ocr_artifacts("COUNlY OF LOS ANGELES")


class TestNormalizeLegalText:
    """Tests for legal text normalization."""
    
    def test_standardize_vs(self):
        """Test various vs formats become 'vs.'."""
        assert "vs." in normalize_legal_text("Plaintiff v. Defendant")
        assert "vs." in normalize_legal_text("Plaintiff VS Defendant")
        assert "vs." in normalize_legal_text("Plaintiff VERSUS Defendant")
    
    def test_standardize_against(self):
        """Test -against- becomes vs."""
        assert "vs." in normalize_legal_text("Plaintiff -against- Defendant")
    
    def test_standardize_case_no(self):
        """Test case number label standardization."""
        assert "NO." in normalize_legal_text("Case No: 12345")
        assert "NO." in normalize_legal_text("Case NO : 12345")


class TestNormalizeCurrency:
    """Tests for currency normalization."""
    
    def test_remove_space_after_dollar(self):
        """Test $ 1234 -> $1234."""
        assert normalize_currency("$ 1234") == "$1,234"
    
    def test_add_commas(self):
        """Test commas added to large numbers."""
        assert "$1,234" in normalize_currency("$1234")
        assert "$12,345" in normalize_currency("$12345")
        assert "$123,456" in normalize_currency("$123456")
    
    def test_preserve_decimals(self):
        """Test decimal amounts preserved."""
        result = normalize_currency("$1234.56")
        assert "$1,234.56" in result


class TestNormalizeDates:
    """Tests for date normalization."""
    
    def test_month_name_conversion(self):
        """Test month names converted to MM/DD/YYYY."""
        assert "10/15/2025" in normalize_dates("October 15, 2025")
        assert "10/15/2025" in normalize_dates("Oct 15, 2025")
        assert "01/05/2025" in normalize_dates("January 5, 2025")
    
    def test_remove_ordinals(self):
        """Test ordinal suffixes removed."""
        assert "15" in normalize_dates("the 15th day")
        assert "1st" not in normalize_dates("October 1st, 2025")
        assert "2nd" not in normalize_dates("October 2nd, 2025")
        assert "3rd" not in normalize_dates("October 3rd, 2025")


class TestNormalizeText:
    """Tests for full text normalization."""
    
    def test_full_normalization(self):
        """Test all normalizations applied."""
        text = "CASE N0.:  12345\nFllED   October 15, 2025\nAmount: $ 1234.56"
        result = normalize_text(text)
        
        assert "CASE NO." in result
        assert "FILED" in result
        assert "10/15/2025" in result
        assert "$1,234.56" in result
    
    def test_selective_normalization(self):
        """Test individual normalizations can be disabled."""
        text = "October 15, 2025"
        
        # With date normalization
        result_with = normalize_text(text, normalize_date=True)
        assert "10/15/2025" in result_with
        
        # Without date normalization
        result_without = normalize_text(text, normalize_date=False)
        assert "October" in result_without
    
    def test_empty_text(self):
        """Test empty text returns empty string."""
        assert normalize_text("") == ""
        assert normalize_text(None) == ""


class TestExtractTextBlocks:
    """Tests for text block extraction."""
    
    def test_split_on_paragraphs(self):
        """Test text split on double newlines."""
        text = "Block 1\n\nBlock 2\n\nBlock 3"
        blocks = extract_text_blocks(text)
        assert len(blocks) == 3
        assert blocks[0] == "Block 1"
        assert blocks[1] == "Block 2"
        assert blocks[2] == "Block 3"
    
    def test_filter_empty_blocks(self):
        """Test empty blocks are filtered out."""
        text = "Block 1\n\n\n\nBlock 2"
        blocks = extract_text_blocks(text)
        assert len(blocks) == 2


class TestFindPosition:
    """Tests for position finding."""
    
    def test_find_pattern(self):
        """Test finding pattern position."""
        text = "Hello World"
        assert find_position(text, "World") == 6
    
    def test_case_insensitive(self):
        """Test case-insensitive search."""
        text = "Hello World"
        assert find_position(text, "WORLD", case_sensitive=False) == 6
    
    def test_not_found(self):
        """Test not found returns None."""
        text = "Hello World"
        assert find_position(text, "xyz") is None


class TestGetContextWindow:
    """Tests for context window extraction."""
    
    def test_context_around_position(self):
        """Test context extracted around position."""
        text = "START middle END"
        context = get_context_window(text, 6, before=3, after=3)
        assert "mid" in context
    
    def test_context_at_start(self):
        """Test context at document start."""
        text = "Hello World"
        context = get_context_window(text, 0, before=10, after=5)
        assert "Hello" in context
    
    def test_context_at_end(self):
        """Test context at document end."""
        text = "Hello World"
        context = get_context_window(text, len(text) - 1, before=5, after=10)
        assert "World" in context


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

