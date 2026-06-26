"""
Preprocessing module for text normalization and document zone detection.

- normalizer.py: Text cleaning and normalization
- zone_detector.py: Document zone segmentation (header, parties, body, stamps)
"""

from .normalizer import normalize_text, normalize_whitespace, clean_ocr_artifacts
from .zone_detector import ZoneDetector, DocumentZones

__all__ = [
    "normalize_text",
    "normalize_whitespace",
    "clean_ocr_artifacts",
    "ZoneDetector",
    "DocumentZones",
]

