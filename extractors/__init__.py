"""
Field extractors module - multi-strategy ensemble extraction for each field.

Each extractor uses 3-5 independent strategies that vote on candidates.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from extractors.base import BaseExtractor, ExtractionCandidate, ExtractionResult
from extractors.case_number import CaseNumberExtractor
from extractors.filing_date import FilingDateExtractor
from extractors.state import StateExtractor
from extractors.county import CountyExtractor
from extractors.court import CourtExtractor
from extractors.name import NameExtractor
from extractors.amount import AmountExtractor

__all__ = [
    "BaseExtractor",
    "ExtractionCandidate",
    "ExtractionResult",
    "CaseNumberExtractor",
    "FilingDateExtractor",
    "StateExtractor",
    "CountyExtractor",
    "CourtExtractor",
    "NameExtractor",
    "AmountExtractor",
]
