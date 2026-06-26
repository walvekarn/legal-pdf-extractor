"""
Court type extractor - extracts court type (not full name).

Strategies:
1. Full court type patterns (SUPERIOR COURT, etc.)
2. Abbreviated patterns (SUP. CT., etc.)
3. Header structure parsing
"""

import re
from typing import Optional, Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from extractors.base import BaseExtractor, ExtractionResult, StrategyType
from config.court_types import COURT_TYPES, get_court_type, is_valid_court_for_state


class CourtExtractor(BaseExtractor):
    """
    Extracts court TYPE from legal documents.
    
    Returns just the type (e.g., "Superior", "Circuit", "District"),
    not the full court name.
    """
    
    field_name = "court"
    
    def extract(self, text: str, zones: Optional[Any] = None,
                context: Optional[dict] = None) -> ExtractionResult:
        """Extract court type from document text."""
        self.reset()
        
        # Get state from context for validation
        state = context.get('state') if context else None
        
        # Get header zone if available
        header_text = text[:3000]
        if zones and hasattr(zones, 'header_zone'):
            header_text = zones.header_zone or header_text
        
        # Strategy 1: Full court type patterns
        self._strategy_full_patterns(header_text, state)
        
        # Strategy 2: IN THE [Type] COURT patterns
        self._strategy_in_the_court(header_text, state)
        
        # Strategy 3: Court type in context
        self._strategy_contextual(header_text, state)
        
        # Ensemble vote
        best_value, score, agreement = self._ensemble_vote()
        
        # Validate against state if available
        warnings = []
        if best_value and state:
            if not is_valid_court_for_state(best_value, state):
                warnings.append(f"Court type '{best_value}' unusual for {state}")
        
        return self._create_result(
            value=best_value,
            score=score,
            strategies_agreed=agreement,
            zone="header",
            zone_correct=True,
            warnings=warnings
        )
    
    def _strategy_full_patterns(self, text: str, state: Optional[str]):
        """Strategy 1: Match full court type patterns from config."""
        text_upper = text.upper()
        
        for court_type, info in COURT_TYPES.items():
            for pattern in info['patterns']:
                matches = list(re.finditer(pattern, text_upper))
                
                for match in matches:
                    # Score based on position (earlier = better)
                    position_bonus = max(0, 30 - (match.start() / 100))
                    score = 70 + position_bonus
                    
                    # Bonus if valid for state
                    if state and is_valid_court_for_state(court_type, state):
                        score += 10
                    
                    self._add_candidate(
                        value=info['canonical'],
                        score=score,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="header",
                        pattern=pattern
                    )
    
    def _strategy_in_the_court(self, text: str, state: Optional[str]):
        """Strategy 2: Match 'IN THE [Type] COURT' patterns."""
        # Build pattern for all court types
        type_names = '|'.join([
            'SUPERIOR', 'DISTRICT', 'CIRCUIT', 'COUNTY', 'JUSTICE',
            'MAGISTRATE', 'SMALL CLAIMS', 'GENERAL SESSIONS', 
            'COMMON PLEAS', 'CIVIL', 'SUPREME', 'MUNICIPAL', 'TRIAL'
        ])
        
        pattern = rf'IN\s+THE\s+({type_names})\s+COURT'
        
        for match in re.finditer(pattern, text, re.IGNORECASE):
            court_type = match.group(1).strip()
            canonical = self._get_canonical_type(court_type)
            
            if canonical:
                score = 85
                if state and is_valid_court_for_state(canonical, state):
                    score += 10
                
                self._add_candidate(
                    value=canonical,
                    score=score,
                    strategy=StrategyType.ANCHOR,
                    position=match.start(),
                    zone="header",
                    pattern="IN THE [Type] COURT"
                )
    
    def _strategy_contextual(self, text: str, state: Optional[str]):
        """Strategy 3: Look for court type near jurisdiction keywords."""
        keywords = ['JUDICIAL', 'DIVISION', 'DEPARTMENT']
        
        for keyword in keywords:
            keyword_match = re.search(r'\b' + keyword + r'\b', text, re.IGNORECASE)
            if keyword_match:
                # Look for court type within 150 chars
                start = max(0, keyword_match.start() - 150)
                end = min(len(text), keyword_match.end() + 150)
                context = text[start:end]
                
                # Try to find a court type
                found_type = get_court_type(context)
                if found_type:
                    self._add_candidate(
                        value=found_type,
                        score=60,
                        strategy=StrategyType.SEMANTIC,
                        position=start,
                        zone="header",
                        pattern=f"Near {keyword}"
                    )
    
    def _get_canonical_type(self, court_type: str) -> Optional[str]:
        """Get canonical court type name from various formats."""
        court_type_upper = court_type.upper().strip()
        
        # Direct mapping
        type_mapping = {
            'SUPERIOR': 'Superior',
            'DISTRICT': 'District',
            'CIRCUIT': 'Circuit',
            'COUNTY': 'County',
            'JUSTICE': 'Justice',
            'MAGISTRATE': 'Magistrate',
            'SMALL CLAIMS': 'Small Claims',
            'GENERAL SESSIONS': 'General Sessions',
            'COMMON PLEAS': 'Common Pleas',
            'CIVIL': 'Civil',
            'SUPREME': 'Supreme',
            'MUNICIPAL': 'Municipal',
            'TRIAL': 'Trial',
            'APPELLATE': 'Appellate',
        }
        
        return type_mapping.get(court_type_upper)
    
    def _normalize_for_voting(self, value: Any) -> str:
        """Normalize court type for voting."""
        if value is None:
            return ""
        return str(value).title().strip()

