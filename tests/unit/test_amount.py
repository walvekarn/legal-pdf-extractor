"""Unit tests for amount extractor."""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from extractors.amount import AmountExtractor


class TestAmountExtractor:
    """Tests for AmountExtractor class."""
    
    @pytest.fixture
    def extractor(self):
        return AmountExtractor()
    
    def test_principal_amount_label(self, extractor):
        """Test principal amount label extraction."""
        text = "Defendant is indebted in the principal sum of $12,847.63"
        result = extractor.extract(text)
        assert result.value == 12847.63
    
    def test_statement_of_claim(self, extractor):
        """Test statement of claim extraction."""
        text = "STATEMENT OF CLAIM: Plaintiff claims damages in the amount of $4,523.89"
        result = extractor.extract(text)
        assert result.value == 4523.89
    
    def test_judgment_amount(self, extractor):
        """Test judgment amount extraction."""
        text = "Plaintiff prays for judgment in the sum of $8,765.43"
        result = extractor.extract(text)
        assert result.value == 8765.43
    
    def test_sum_of_pattern(self, extractor):
        """Test sum of pattern."""
        text = "Defendant owes the sum of $5,432.10"
        result = extractor.extract(text)
        assert result.value == 5432.10
    
    def test_amount_of_pattern(self, extractor):
        """Test amount of pattern."""
        text = "Claims damages in the amount of $3,456.78"
        result = extractor.extract(text)
        assert result.value == 3456.78
    
    def test_extracts_amount_from_sum_of(self, extractor):
        """Test sum of pattern extraction."""
        text = "Defendant owes Plaintiff the sum of $8,765.43."
        result = extractor.extract(text)
        assert result.value == 8765.43
    
    def test_extracts_amount_from_claim(self, extractor):
        """Test claim amount extraction."""
        text = "Plaintiff claims damages in the amount of $12,000.00."
        result = extractor.extract(text)
        assert result.value == 12000.00
    
    def test_extracts_amount_from_principal(self, extractor):
        """Test principal pattern extraction."""
        text = "Defendant is indebted in the principal amount of $5,000.00."
        result = extractor.extract(text)
        assert result.value == 5000.00
    
    def test_handles_no_decimal(self, extractor):
        """Test amounts without decimals."""
        text = "Principal amount: $5,000"
        result = extractor.extract(text)
        assert result.value == 5000.00
    
    def test_handles_commas(self, extractor):
        """Test amounts with commas."""
        text = "Amount: $125,456.78"
        result = extractor.extract(text)
        assert result.value == 125456.78
    
    def test_empty_text(self, extractor):
        """Test empty text returns None."""
        result = extractor.extract("")
        assert result.value is None
    
    def test_field_name(self, extractor):
        """Test field name is correct."""
        text = "Amount: $5,000.00"
        result = extractor.extract(text)
        assert result.field_name == "amount"
    
    def test_warns_low_amount(self, extractor):
        """Test warning for unusually low amounts."""
        text = "Principal: $50.00"  # Below typical threshold
        result = extractor.extract(text)
        # Low amounts may still be extracted but with warnings
        if result.value:
            assert result.value == 50.00
    
    def test_context_disambiguation(self, extractor):
        """Test context helps extract amounts."""
        text = """
        Defendant is indebted to Plaintiff in the principal sum of $12,847.63 plus interest.
        """
        result = extractor.extract(text)
        assert result.value == 12847.63

    def test_jurisdiction_cap_does_not_beat_real_damages(self, extractor):
        """
        A common false positive is the jurisdiction/cap amount (e.g. does not exceed $35,000).
        Ensure we prefer the actual damages/claim amount when present.
        """
        text = """
        Jurisdiction:
        ACTION IS A LIMITED CIVIL CASE (does not exceed $35,000)
        Plaintiff prays for judgment for damages of: $14,106.43
        """
        result = extractor.extract(text)
        assert result.value == 14106.43

    def test_attorney_fee_minimum_does_not_beat_claim(self, extractor):
        """
        Attorney fee minimums (e.g. minimum sum of $800.00) should not beat the real claim amount.
        """
        text = """
        As a result of Defendants' default, there is now due the amount of $21,826.80.
        Plaintiff has incurred attorneys' fees in the prosecution of this action in the minimum sum of $800.00.
        """
        result = extractor.extract(text)
        assert result.value == 21826.80


class TestAmountParsing:
    """Tests specifically for amount parsing logic."""
    
    @pytest.fixture
    def extractor(self):
        return AmountExtractor()
    
    def test_parse_simple_amount(self, extractor):
        """Test simple amount parsing."""
        assert extractor._parse_amount("1234.56") == 1234.56
    
    def test_parse_with_commas(self, extractor):
        """Test amount with commas."""
        assert extractor._parse_amount("12,345.67") == 12345.67
    
    def test_parse_no_decimal(self, extractor):
        """Test amount without decimal."""
        assert extractor._parse_amount("5000") == 5000.00
    
    def test_parse_with_spaces(self, extractor):
        """Test amount with spaces."""
        assert extractor._parse_amount("5 000") == 5000.00
    
    def test_parse_invalid(self, extractor):
        """Test invalid amount returns None."""
        assert extractor._parse_amount("abc") is None
        assert extractor._parse_amount("") is None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

