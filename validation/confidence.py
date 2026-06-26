"""
Confidence scoring for extraction results.

Calibrates confidence based on multiple signals:
- Raw extraction score
- Strategy agreement
- Zone correctness
- Cross-field validation
- Pattern match quality
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from enum import Enum
from dataclasses import dataclass
from typing import Optional


class ConfidenceLevel(Enum):
    """Confidence levels for extraction results."""
    HIGH = "HIGH"           # >= 80: Likely correct, auto-accept
    MEDIUM = "MEDIUM"       # 50-79: Probably correct, may need review
    LOW = "LOW"             # < 50: Uncertain, needs human review
    VERY_LOW = "VERY_LOW"   # < 25: Likely incorrect


@dataclass
class ConfidenceScore:
    """Detailed confidence score with breakdown."""
    
    field_name: str
    raw_score: float
    adjusted_score: float
    level: ConfidenceLevel
    
    # Score components
    extraction_score: float = 0.0
    agreement_bonus: float = 0.0
    zone_bonus: float = 0.0
    validation_adjustment: float = 0.0
    
    # Explanation
    factors: list[str] = None
    
    def __post_init__(self):
        if self.factors is None:
            self.factors = []
    
    @property
    def needs_review(self) -> bool:
        """Check if this extraction needs human review."""
        return self.level in [ConfidenceLevel.LOW, ConfidenceLevel.VERY_LOW]
    
    @property
    def is_confident(self) -> bool:
        """Check if we're confident in this extraction."""
        return self.level == ConfidenceLevel.HIGH


class ConfidenceScorer:
    """
    Calibrates confidence scores for extraction results.
    
    Uses multiple signals to produce a final confidence score
    that reflects the likelihood of correctness.
    """
    
    # Thresholds for confidence levels
    HIGH_THRESHOLD = 80
    MEDIUM_THRESHOLD = 50
    LOW_THRESHOLD = 25
    
    # Weights for different score components
    AGREEMENT_WEIGHT = 15  # Points per additional agreeing strategy
    ZONE_BONUS = 10        # Bonus for extraction from expected zone
    ZONE_PENALTY = -15     # Penalty for extraction from wrong zone
    
    def __init__(self):
        """Initialize confidence scorer."""
        self.expected_zones = {
            'case_number': 'header',
            'state': 'header',
            'county': 'header',
            'court': 'header',
            'filing_date': 'stamp',
            'defendant_name': 'parties',
            'amount': 'body',
        }
    
    def score(self, field_name: str, 
              raw_score: float,
              strategies_agreed: int = 1,
              zone: str = 'unknown',
              validation_adjustment: float = 0.0,
              pattern_matched: bool = False) -> ConfidenceScore:
        """
        Calculate calibrated confidence score.
        
        Args:
            field_name: Name of the field
            raw_score: Raw extraction score from ensemble
            strategies_agreed: Number of strategies that agreed
            zone: Zone where extraction was found
            validation_adjustment: Adjustment from cross-validation
            pattern_matched: Whether a specific pattern was matched
            
        Returns:
            ConfidenceScore with breakdown
        """
        factors = []
        
        # Base extraction score (normalize to 0-60 range)
        extraction_score = min(60, raw_score * 0.6)
        factors.append(f"Base score: {extraction_score:.1f}")
        
        # Agreement bonus
        agreement_bonus = (strategies_agreed - 1) * self.AGREEMENT_WEIGHT
        agreement_bonus = min(30, max(0, agreement_bonus))  # Cap at 30
        if agreement_bonus > 0:
            factors.append(f"Agreement bonus ({strategies_agreed} strategies): +{agreement_bonus:.1f}")
        
        # Zone bonus/penalty
        expected_zone = self.expected_zones.get(field_name, 'unknown')
        if zone == expected_zone:
            zone_bonus = self.ZONE_BONUS
            factors.append(f"Zone match ({zone}): +{zone_bonus}")
        elif zone == 'unknown':
            zone_bonus = 0
        else:
            zone_bonus = self.ZONE_PENALTY
            factors.append(f"Zone mismatch (expected {expected_zone}, got {zone}): {zone_bonus}")
        
        # Pattern match bonus
        pattern_bonus = 10 if pattern_matched else 0
        if pattern_bonus > 0:
            factors.append(f"Pattern match: +{pattern_bonus}")
        
        # Validation adjustment
        if validation_adjustment != 0:
            factors.append(f"Validation adjustment: {validation_adjustment:+.1f}")
        
        # Calculate adjusted score
        adjusted_score = (
            extraction_score + 
            agreement_bonus + 
            zone_bonus + 
            pattern_bonus +
            validation_adjustment
        )
        
        # Clamp to 0-100
        adjusted_score = max(0, min(100, adjusted_score))
        
        # Determine level
        level = self._get_level(adjusted_score)
        
        return ConfidenceScore(
            field_name=field_name,
            raw_score=raw_score,
            adjusted_score=adjusted_score,
            level=level,
            extraction_score=extraction_score,
            agreement_bonus=agreement_bonus,
            zone_bonus=zone_bonus,
            validation_adjustment=validation_adjustment,
            factors=factors
        )
    
    def _get_level(self, score: float) -> ConfidenceLevel:
        """Determine confidence level from score."""
        if score >= self.HIGH_THRESHOLD:
            return ConfidenceLevel.HIGH
        elif score >= self.MEDIUM_THRESHOLD:
            return ConfidenceLevel.MEDIUM
        elif score >= self.LOW_THRESHOLD:
            return ConfidenceLevel.LOW
        else:
            return ConfidenceLevel.VERY_LOW
    
    def score_all(self, extraction_results: dict, 
                  validation_adjustments: dict[str, float] = None) -> dict[str, ConfidenceScore]:
        """
        Score all extraction results.
        
        Args:
            extraction_results: Dict of field_name -> ExtractionResult
            validation_adjustments: Dict of field_name -> adjustment
            
        Returns:
            Dict of field_name -> ConfidenceScore
        """
        if validation_adjustments is None:
            validation_adjustments = {}
        
        scores = {}
        
        for field_name, result in extraction_results.items():
            validation_adj = validation_adjustments.get(field_name, 0.0)
            
            # Get raw score and other details from ExtractionResult
            raw_score = getattr(result, 'confidence_score', 50)
            strategies = getattr(result, 'strategies_agreed', 1)
            zone = getattr(result, 'zone', 'unknown')
            
            # Check if a specific pattern was matched
            pattern_matched = bool(getattr(result, 'candidates', None))
            
            scores[field_name] = self.score(
                field_name=field_name,
                raw_score=raw_score,
                strategies_agreed=strategies,
                zone=zone,
                validation_adjustment=validation_adj,
                pattern_matched=pattern_matched
            )
        
        return scores


def calculate_document_confidence(field_scores: dict[str, ConfidenceScore]) -> float:
    """
    Calculate overall document confidence from field scores.
    
    Uses weighted average with more weight on important fields.
    
    Args:
        field_scores: Dict of field_name -> ConfidenceScore
        
    Returns:
        Overall confidence (0-100)
    """
    # Field weights (higher = more important)
    weights = {
        'case_number': 1.5,
        'defendant_name': 1.5,
        'amount': 1.3,
        'filing_date': 1.2,
        'state': 1.0,
        'county': 0.8,
        'court': 0.8,
    }
    
    total_weight = 0
    weighted_sum = 0
    
    for field_name, score in field_scores.items():
        weight = weights.get(field_name, 1.0)
        weighted_sum += score.adjusted_score * weight
        total_weight += weight
    
    if total_weight == 0:
        return 0.0
    
    return weighted_sum / total_weight


def get_review_queue(field_scores: dict[str, ConfidenceScore]) -> list[str]:
    """
    Get list of fields that need human review.
    
    Args:
        field_scores: Dict of field_name -> ConfidenceScore
        
    Returns:
        List of field names needing review
    """
    return [
        field_name for field_name, score in field_scores.items()
        if score.needs_review
    ]

