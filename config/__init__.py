"""
Configuration module containing all pattern libraries and mappings.

- patterns.py: Jurisdiction-specific case number patterns
- court_types.py: Court type mappings and variations
- state_maps.py: State abbreviations, full names, county lists
- negative_patterns.py: Patterns for what NOT to extract
"""

from .state_maps import STATE_MAP, STATE_FULL_NAMES, COUNTY_BY_STATE
from .court_types import COURT_TYPES, COURT_TYPE_PATTERNS
from .patterns import JURISDICTION_CASE_PATTERNS, GENERIC_CASE_PATTERNS
from .negative_patterns import NEGATIVE_PATTERNS

__all__ = [
    "STATE_MAP",
    "STATE_FULL_NAMES", 
    "COUNTY_BY_STATE",
    "COURT_TYPES",
    "COURT_TYPE_PATTERNS",
    "JURISDICTION_CASE_PATTERNS",
    "GENERIC_CASE_PATTERNS",
    "NEGATIVE_PATTERNS",
]

