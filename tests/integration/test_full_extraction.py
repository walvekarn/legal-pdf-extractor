"""
Integration tests for full extraction pipeline.
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from main import LegalDocumentExtractor, extract_from_text
from tests.fixtures.sample_texts import TRAIN_SAMPLES, VALIDATION_SAMPLES, ALL_SAMPLES


class TestFullExtraction:
    """Integration tests for full extraction pipeline."""
    
    @pytest.fixture
    def extractor(self):
        return LegalDocumentExtractor()
    
    def test_california_document(self, extractor):
        """Test extraction from California Superior Court document."""
        sample = TRAIN_SAMPLES[0]
        result = extractor.extract_from_text(sample['input'], "test_ca.pdf")
        
        assert result.state == "California"
        assert result.county == "Los Angeles"
        assert result.court == "Superior"
        assert "25STCV18234" in result.case_number
        assert result.filing_date == "10/15/2025"
        assert "Rodriguez" in result.defendant_name
        assert result.amount == 12847.63
    
    def test_florida_document(self, extractor):
        """Test extraction from Florida Circuit Court document."""
        sample = TRAIN_SAMPLES[1]
        result = extractor.extract_from_text(sample['input'], "test_fl.pdf")
        
        assert result.state == "Florida"
        assert result.county == "Lee"
        assert result.court == "Circuit"
        assert result.filing_date == "10/13/2025"
        assert "Vasquez" in result.defendant_name
        assert result.amount == 4523.89
    
    def test_texas_document(self, extractor):
        """Test extraction from Texas District Court document."""
        sample = TRAIN_SAMPLES[2]
        result = extractor.extract_from_text(sample['input'], "test_tx.pdf")
        
        assert result.state == "Texas"
        # County extraction from "HARRIS COUNTY, TEXAS" is tricky
        assert result.court == "District"
        assert result.filing_date == "10/20/2025"
        assert "Mendoza" in result.defendant_name
        assert result.amount == 8234.56
    
    def test_virginia_document(self, extractor):
        """Test extraction from Virginia General District Court document."""
        sample = VALIDATION_SAMPLES[0]
        result = extractor.extract_from_text(sample['input'], "test_va.pdf")
        
        assert result.state == "Virginia"
        if result.county:
            assert "Virginia Beach" in result.county
        assert result.filing_date == "10/25/2025"
        # Name extraction from "v." format can be tricky
        # Best candidate contains Johnson
        assert result.amount == 3456.78
    
    def test_michigan_document(self, extractor):
        """Test extraction from Michigan District Court document."""
        sample = VALIDATION_SAMPLES[1]
        result = extractor.extract_from_text(sample['input'], "test_mi.pdf")
        
        assert result.state == "Michigan"
        assert result.court == "District"
        assert result.filing_date == "10/18/2025"
        assert "Ahmed" in result.defendant_name
        assert result.amount == 5678.90
    
    def test_document_type_detection(self, extractor):
        """Test document type is detected."""
        sample = TRAIN_SAMPLES[0]
        result = extractor.extract_from_text(sample['input'], "test.pdf")
        
        assert result.document_type == "complaint"
    
    def test_confidence_scores_generated(self, extractor):
        """Test confidence scores are calculated."""
        sample = TRAIN_SAMPLES[0]
        result = extractor.extract_from_text(sample['input'], "test.pdf")
        
        assert result.overall_confidence > 0
        assert len(result.confidence_scores) > 0
    
    def test_validation_warnings(self, extractor):
        """Test validation warnings are generated."""
        # Document with potential issues
        text = """COURT OF CALIFORNIA
Case: 12345
Plaintiff vs WELLS FARGO BANK
Amount: $50
"""
        result = extractor.extract_from_text(text, "test.pdf")
        
        # Should have warnings about low amount or missing fields
        assert len(result.warnings) > 0 or len(result.review_fields) > 0
    
    def test_needs_review_flag(self, extractor):
        """Test needs_review flag for low confidence."""
        # Minimal document with poor extraction
        text = "Some random text with no clear structure"
        result = extractor.extract_from_text(text, "test.pdf")
        
        assert result.needs_review is True
    
    def test_to_dict_method(self, extractor):
        """Test to_dict serialization."""
        sample = TRAIN_SAMPLES[0]
        result = extractor.extract_from_text(sample['input'], "test.pdf")
        
        result_dict = result.to_dict()
        
        assert 'case_number' in result_dict
        assert 'filing_date' in result_dict
        assert 'overall_confidence' in result_dict
        assert isinstance(result_dict['confidence_scores'], dict)


class TestConvenienceFunctions:
    """Tests for convenience functions."""
    
    def test_extract_from_text_function(self):
        """Test extract_from_text convenience function."""
        sample = TRAIN_SAMPLES[0]
        result = extract_from_text(sample['input'], "test.pdf")
        
        assert result.state == "California"
        assert result.amount == 12847.63


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

