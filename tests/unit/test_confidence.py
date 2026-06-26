"""Unit tests for confidence.py"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from validation.confidence import (
    ConfidenceScorer, ConfidenceScore, ConfidenceLevel,
    calculate_document_confidence, get_review_queue
)


class TestConfidenceScorer:
    """Tests for ConfidenceScorer class."""
    
    @pytest.fixture
    def scorer(self):
        return ConfidenceScorer()
    
    def test_high_confidence_score(self, scorer):
        """Test high confidence with good signals."""
        score = scorer.score(
            field_name='case_number',
            raw_score=90,
            strategies_agreed=3,
            zone='header',
            pattern_matched=True
        )
        assert score.level == ConfidenceLevel.HIGH
        assert score.adjusted_score >= 80
    
    def test_low_confidence_score(self, scorer):
        """Test low confidence with poor signals."""
        score = scorer.score(
            field_name='case_number',
            raw_score=30,
            strategies_agreed=1,
            zone='unknown',
            pattern_matched=False
        )
        assert score.level in [ConfidenceLevel.LOW, ConfidenceLevel.VERY_LOW, ConfidenceLevel.MEDIUM]
        assert score.adjusted_score < 80
    
    def test_agreement_bonus(self, scorer):
        """Test agreement bonus increases score."""
        score_single = scorer.score(
            field_name='case_number',
            raw_score=50,
            strategies_agreed=1,
            zone='header'
        )
        
        score_multiple = scorer.score(
            field_name='case_number',
            raw_score=50,
            strategies_agreed=3,
            zone='header'
        )
        
        assert score_multiple.adjusted_score > score_single.adjusted_score
        assert score_multiple.agreement_bonus > score_single.agreement_bonus
    
    def test_zone_bonus(self, scorer):
        """Test zone match bonus."""
        score_correct = scorer.score(
            field_name='case_number',
            raw_score=50,
            strategies_agreed=1,
            zone='header'  # Expected zone
        )
        
        score_wrong = scorer.score(
            field_name='case_number',
            raw_score=50,
            strategies_agreed=1,
            zone='body'  # Wrong zone
        )
        
        assert score_correct.adjusted_score > score_wrong.adjusted_score
    
    def test_validation_adjustment(self, scorer):
        """Test validation adjustment affects score."""
        score_positive = scorer.score(
            field_name='case_number',
            raw_score=50,
            strategies_agreed=1,
            zone='header',
            validation_adjustment=10
        )
        
        score_negative = scorer.score(
            field_name='case_number',
            raw_score=50,
            strategies_agreed=1,
            zone='header',
            validation_adjustment=-10
        )
        
        assert score_positive.adjusted_score > score_negative.adjusted_score
    
    def test_score_clamped_to_range(self, scorer):
        """Test score is clamped to 0-100."""
        score_high = scorer.score(
            field_name='case_number',
            raw_score=200,  # Very high
            strategies_agreed=5,
            zone='header',
            validation_adjustment=50
        )
        
        score_low = scorer.score(
            field_name='case_number',
            raw_score=0,
            strategies_agreed=0,
            zone='body',
            validation_adjustment=-100
        )
        
        assert score_high.adjusted_score <= 100
        assert score_low.adjusted_score >= 0
    
    def test_needs_review_property(self, scorer):
        """Test needs_review property."""
        high_score = scorer.score('case_number', 90, 3, 'header')
        low_score = scorer.score('case_number', 20, 1, 'unknown')
        
        assert not high_score.needs_review
        assert low_score.needs_review
    
    def test_is_confident_property(self, scorer):
        """Test is_confident property."""
        high_score = scorer.score('case_number', 90, 3, 'header', pattern_matched=True)
        
        assert high_score.is_confident


class TestConfidenceLevel:
    """Tests for ConfidenceLevel enum."""
    
    def test_levels_exist(self):
        """Test all levels exist."""
        assert ConfidenceLevel.HIGH
        assert ConfidenceLevel.MEDIUM
        assert ConfidenceLevel.LOW
        assert ConfidenceLevel.VERY_LOW


class TestConfidenceScore:
    """Tests for ConfidenceScore dataclass."""
    
    def test_factors_list(self):
        """Test factors list is populated."""
        scorer = ConfidenceScorer()
        score = scorer.score('case_number', 50, 2, 'header', 5)
        
        assert len(score.factors) > 0
        assert any('Base' in f for f in score.factors)


class TestCalculateDocumentConfidence:
    """Tests for calculate_document_confidence function."""
    
    def test_weighted_average(self):
        """Test document confidence is weighted average."""
        scorer = ConfidenceScorer()
        
        scores = {
            'case_number': scorer.score('case_number', 80, 2, 'header'),
            'defendant_name': scorer.score('defendant_name', 60, 1, 'parties'),
            'amount': scorer.score('amount', 70, 2, 'body'),
        }
        
        doc_confidence = calculate_document_confidence(scores)
        assert 0 <= doc_confidence <= 100
    
    def test_empty_scores(self):
        """Test empty scores returns 0."""
        assert calculate_document_confidence({}) == 0.0


class TestGetReviewQueue:
    """Tests for get_review_queue function."""
    
    def test_returns_low_confidence_fields(self):
        """Test review queue contains low confidence fields."""
        scorer = ConfidenceScorer()
        
        scores = {
            'case_number': scorer.score('case_number', 90, 3, 'header', pattern_matched=True),
            'defendant_name': scorer.score('defendant_name', 20, 1, 'unknown'),
        }
        
        queue = get_review_queue(scores)
        
        assert 'defendant_name' in queue
        assert 'case_number' not in queue
    
    def test_empty_queue_for_high_confidence(self):
        """Test empty queue when all high confidence."""
        scorer = ConfidenceScorer()
        
        scores = {
            'case_number': scorer.score('case_number', 95, 3, 'header', pattern_matched=True),
            'defendant_name': scorer.score('defendant_name', 90, 2, 'parties', pattern_matched=True),
        }
        
        queue = get_review_queue(scores)
        assert len(queue) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

