"""
Validation module for cross-field consistency checking and confidence scoring.

- cross_validator.py: Validates field consistency (e.g., case format matches state)
- confidence.py: Multi-signal confidence calibration
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from validation.cross_validator import CrossValidator, ValidationResult, validate_extractions
from validation.confidence import (
    ConfidenceScorer, ConfidenceScore, ConfidenceLevel,
    calculate_document_confidence, get_review_queue
)

__all__ = [
    "CrossValidator",
    "ValidationResult",
    "validate_extractions",
    "ConfidenceScorer",
    "ConfidenceScore",
    "ConfidenceLevel",
    "calculate_document_confidence",
    "get_review_queue",
]
