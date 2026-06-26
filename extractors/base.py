"""
Base extractor class and common extraction utilities.

All field extractors inherit from BaseExtractor and implement
multi-strategy ensemble extraction.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Any
from enum import Enum


class StrategyType(Enum):
    """Types of extraction strategies."""
    ANCHOR = "anchor"           # Labeled patterns (CASE NO.:, Filed:, etc.)
    STRUCTURAL = "structural"   # Position-based (first in header, etc.)
    SEMANTIC = "semantic"       # Keyword proximity
    JURISDICTION = "jurisdiction"  # State-specific patterns
    FALLBACK = "fallback"       # Generic patterns


@dataclass
class ExtractionCandidate:
    """A candidate extraction with scoring details."""
    
    value: Any
    score: float
    strategy: StrategyType
    position: int = 0
    zone: str = "unknown"
    pattern_matched: str = ""
    context: str = ""
    
    def __lt__(self, other):
        """Allow sorting by score."""
        return self.score < other.score


@dataclass 
class ExtractionResult:
    """Final extraction result with confidence details."""
    
    field_name: str
    value: Optional[Any]
    confidence_score: float
    confidence_level: str  # HIGH, MEDIUM, LOW
    candidates: list[ExtractionCandidate] = field(default_factory=list)
    strategies_agreed: int = 0
    zone: str = "unknown"
    warnings: list[str] = field(default_factory=list)
    
    @property
    def is_high_confidence(self) -> bool:
        return self.confidence_level == "HIGH"
    
    @property
    def needs_review(self) -> bool:
        return self.confidence_level == "LOW"


class BaseExtractor(ABC):
    """
    Abstract base class for field extractors.
    
    Each extractor implements multiple strategies that vote on candidates.
    The ensemble voting combines results for maximum accuracy.
    """
    
    # Subclasses should set this
    field_name: str = "unknown"
    
    def __init__(self):
        """Initialize the extractor."""
        self.candidates: list[ExtractionCandidate] = []
    
    @abstractmethod
    def extract(self, text: str, zones: Optional[Any] = None, 
                context: Optional[dict] = None) -> ExtractionResult:
        """
        Extract field value from text.
        
        Args:
            text: Document text (normalized)
            zones: DocumentZones object with zone boundaries
            context: Additional context (e.g., detected state for case number validation)
            
        Returns:
            ExtractionResult with value, confidence, and details
        """
        pass
    
    def _add_candidate(self, value: Any, score: float, strategy: StrategyType,
                       position: int = 0, zone: str = "unknown",
                       pattern: str = "", context: str = ""):
        """Add a candidate extraction."""
        candidate = ExtractionCandidate(
            value=value,
            score=score,
            strategy=strategy,
            position=position,
            zone=zone,
            pattern_matched=pattern,
            context=context
        )
        self.candidates.append(candidate)
    
    def _ensemble_vote(self) -> tuple[Optional[Any], float, int]:
        """
        Perform ensemble voting on candidates.
        
        Returns:
            (best_value, score, num_strategies_agreed)
        """
        if not self.candidates:
            return None, 0.0, 0
        
        # Group candidates by normalized value
        value_scores: dict[str, list[ExtractionCandidate]] = {}
        
        for candidate in self.candidates:
            key = self._normalize_for_voting(candidate.value)
            if key not in value_scores:
                value_scores[key] = []
            value_scores[key].append(candidate)
        
        # Calculate aggregate scores
        best_value = None
        best_score = 0.0
        best_agreement = 0
        
        for key, candidates in value_scores.items():
            # Sum of scores
            total_score = sum(c.score for c in candidates)
            
            # Agreement bonus: multiple strategies finding same value
            strategies = set(c.strategy for c in candidates)
            agreement_bonus = (len(strategies) - 1) * 15  # 15 points per additional strategy
            
            total_score += agreement_bonus
            
            if total_score > best_score:
                best_score = total_score
                best_value = candidates[0].value  # Use first candidate's original value
                best_agreement = len(strategies)
        
        return best_value, best_score, best_agreement
    
    def _normalize_for_voting(self, value: Any) -> str:
        """
        Normalize value for voting comparison.
        Subclasses can override for field-specific normalization.
        """
        if value is None:
            return ""
        return str(value).upper().strip()
    
    def _calculate_confidence(self, score: float, 
                              strategies_agreed: int,
                              zone_correct: bool = True) -> tuple[float, str]:
        """
        Calculate confidence score and level.
        
        Args:
            score: Raw ensemble score
            strategies_agreed: Number of strategies that agreed
            zone_correct: Whether extraction came from expected zone
            
        Returns:
            (confidence_score, confidence_level)
        """
        # Normalize score to 0-100
        confidence = min(100, score)
        
        # Agreement bonus
        if strategies_agreed >= 3:
            confidence = min(100, confidence + 10)
        elif strategies_agreed >= 2:
            confidence = min(100, confidence + 5)
        
        # Zone penalty
        if not zone_correct:
            confidence *= 0.85
        
        # Determine level
        if confidence >= 75:
            level = "HIGH"
        elif confidence >= 50:
            level = "MEDIUM"
        else:
            level = "LOW"
        
        return confidence, level
    
    def _create_result(self, value: Optional[Any], score: float,
                       strategies_agreed: int, zone: str = "unknown",
                       zone_correct: bool = True,
                       warnings: Optional[list[str]] = None) -> ExtractionResult:
        """Create the final extraction result."""
        confidence, level = self._calculate_confidence(score, strategies_agreed, zone_correct)
        
        return ExtractionResult(
            field_name=self.field_name,
            value=value,
            confidence_score=confidence,
            confidence_level=level,
            candidates=self.candidates.copy(),
            strategies_agreed=strategies_agreed,
            zone=zone,
            warnings=warnings or []
        )
    
    def reset(self):
        """Reset candidates for new extraction."""
        self.candidates = []


def normalize_extracted_value(value: str) -> str:
    """
    Common normalization for extracted string values.
    """
    if not value:
        return ""
    
    # Strip whitespace
    value = value.strip()
    
    # Collapse internal whitespace
    import re
    value = re.sub(r'\s+', ' ', value)
    
    return value


def title_case_smart(text: str) -> str:
    """
    Smart title casing that handles special cases like O'Brien, McDonald.
    """
    if not text:
        return ""
    
    # Simple title case first
    result = text.title()
    
    # Fix common patterns
    import re
    
    # O'Brien, O'Connor, etc.
    result = re.sub(r"O'([a-z])", lambda m: f"O'{m.group(1).upper()}", result)
    
    # McDonald, MacGregor, etc.
    result = re.sub(r"\bMc([a-z])", lambda m: f"Mc{m.group(1).upper()}", result)
    result = re.sub(r"\bMac([a-z])", lambda m: f"Mac{m.group(1).upper()}", result)
    
    # De La, Van Der, etc. - lowercase articles
    result = re.sub(r"\bDe\s+La\b", "De La", result)
    result = re.sub(r"\bVan\s+Der\b", "Van Der", result)
    result = re.sub(r"\bVon\b", "Von", result)
    
    return result

