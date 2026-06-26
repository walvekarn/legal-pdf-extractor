"""
State extractor - extracts and normalizes US state names.

Strategies:
1. Full state name match (highest confidence)
2. STATE OF XX pattern with abbreviation expansion
3. Standalone abbreviation in header
"""

import re
from typing import Optional, Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from extractors.base import BaseExtractor, ExtractionResult, StrategyType
from config.state_maps import STATE_MAP, STATE_FULL_NAMES, get_state_from_abbrev


class StateExtractor(BaseExtractor):
    """
    Extracts US state from legal documents.
    
    Returns full state name (e.g., "California" not "CA").
    """
    
    field_name = "state"
    
    def extract(self, text: str, zones: Optional[Any] = None,
                context: Optional[dict] = None) -> ExtractionResult:
        """Extract state from document text."""
        self.reset()
        
        # Get header zone if available
        header_text = text[:3000]  # Default to first 3000 chars
        if zones and hasattr(zones, 'header_zone'):
            header_text = zones.header_zone or header_text

        # Broader snippet for court-system clue phrases that may appear outside header zone
        clue_text = text[:8000]
        
        # Strategy 1: Full state name match (highest priority)
        self._strategy_full_name(header_text)
        
        # Strategy 2: STATE OF XX pattern
        self._strategy_state_of_pattern(header_text)
        
        # Strategy 3: COMMONWEALTH OF pattern (VA, MA, PA, KY)
        self._strategy_commonwealth_pattern(header_text)

        # Strategy 3b: Court-system clue phrases (helps portals/emails where only addresses have ST ZIP)
        self._strategy_court_system_clues(clue_text)
        
        # Strategy 4: Abbreviation in header context
        self._strategy_abbreviation(header_text)
        
        # Ensemble vote
        best_value, score, agreement = self._ensemble_vote()
        
        # Determine zone
        zone = "header" if zones and hasattr(zones, 'is_in_header') else "unknown"
        
        return self._create_result(
            value=best_value,
            score=score,
            strategies_agreed=agreement,
            zone=zone,
            zone_correct=True  # State should be in header
        )
    
    def _strategy_full_name(self, text: str):
        """Strategy 1: Match full state names."""
        text_upper = text.upper()
        
        for state_name in STATE_FULL_NAMES:
            # Look for state name with word boundaries
            pattern = r'\b' + re.escape(state_name.upper()) + r'\b'
            match = re.search(pattern, text_upper)
            
            if match:
                # Higher score for earlier position
                position_score = max(0, 40 - (match.start() / 100))
                score = 60 + position_score  # Base 60 + position bonus
                
                self._add_candidate(
                    value=state_name,
                    score=score,
                    strategy=StrategyType.ANCHOR,
                    position=match.start(),
                    zone="header",
                    pattern=f"Full name: {state_name}"
                )
    
    def _strategy_state_of_pattern(self, text: str):
        """Strategy 2: Match 'STATE OF XX' patterns."""
        # STATE OF [Full Name]
        pattern1 = r'STATE\s+OF\s+([A-Z][a-zA-Z\s]+?)(?:\s*\n|\s+COUNTY|\s+IN\s+AND)'
        for match in re.finditer(pattern1, text, re.IGNORECASE):
            state_name = match.group(1).strip()
            # Validate it's a real state
            if state_name.title() in STATE_FULL_NAMES:
                self._add_candidate(
                    value=state_name.title(),
                    score=85,
                    strategy=StrategyType.ANCHOR,
                    position=match.start(),
                    zone="header",
                    pattern="STATE OF [Name]"
                )
        
        # STATE OF [Abbreviation]
        pattern2 = r'STATE\s+OF\s+([A-Z]{2})\b'
        for match in re.finditer(pattern2, text, re.IGNORECASE):
            abbrev = match.group(1).upper()
            full_name = get_state_from_abbrev(abbrev)
            if full_name:
                self._add_candidate(
                    value=full_name,
                    score=80,
                    strategy=StrategyType.ANCHOR,
                    position=match.start(),
                    zone="header",
                    pattern=f"STATE OF {abbrev}"
                )
    
    def _strategy_commonwealth_pattern(self, text: str):
        """Strategy 3: Match 'COMMONWEALTH OF' patterns."""
        pattern = r'COMMONWEALTH\s+OF\s+([A-Z][a-zA-Z]+)'
        for match in re.finditer(pattern, text, re.IGNORECASE):
            state_name = match.group(1).strip().title()
            if state_name in STATE_FULL_NAMES:
                self._add_candidate(
                    value=state_name,
                    score=85,
                    strategy=StrategyType.ANCHOR,
                    position=match.start(),
                    zone="header",
                    pattern="COMMONWEALTH OF"
                )
    
    def _strategy_abbreviation(self, text: str):
        """Strategy 4: Match state abbreviations in header context."""
        # Abbreviations to skip (too common as words)
        SKIP_ABBREVS = {'IN', 'OR', 'ME', 'OK', 'HI', 'OH'}
        
        # Look for abbreviations near court keywords
        court_keywords = ['COURT', 'JUDICIAL', 'DISTRICT', 'CIRCUIT', 'SUPERIOR']
        
        for keyword in court_keywords:
            keyword_match = re.search(r'\b' + keyword + r'\b', text, re.IGNORECASE)
            if keyword_match:
                # Look for state abbreviation within 200 chars
                start = max(0, keyword_match.start() - 100)
                end = min(len(text), keyword_match.end() + 100)
                context = text[start:end]
                
                for abbrev in STATE_MAP.keys():
                    # Skip ambiguous abbreviations
                    if abbrev in SKIP_ABBREVS:
                        continue
                    
                    # Look for standalone abbreviation with context
                    # Must be followed by comma or end of line (e.g. "TX," or "TX\n")
                    abbrev_pattern = r'\b' + abbrev + r'(?:\s*,|\s*\n|\s*$)'
                    if re.search(abbrev_pattern, context):
                        full_name = get_state_from_abbrev(abbrev)
                        if full_name:
                            self._add_candidate(
                                value=full_name,
                                score=60,
                                strategy=StrategyType.SEMANTIC,
                                position=start,
                                zone="header",
                                pattern=f"Abbreviation near {keyword}"
                            )

        # Also match common "ST ZIP" patterns, useful for emails/portals (e.g., "Ft Myers FL 33901").
        # Keep this lower confidence than true court/system markers to avoid choosing party-address states.
        for match in re.finditer(r'\b([A-Z]{2})\s+(\d{5})(?:-\d{4})?\b', text, re.IGNORECASE):
            abbrev = match.group(1).upper()
            if abbrev in SKIP_ABBREVS:
                continue
            full_name = get_state_from_abbrev(abbrev)
            if full_name:
                self._add_candidate(
                    value=full_name,
                    score=35,
                    strategy=StrategyType.SEMANTIC,
                    position=match.start(),
                    zone="header",
                    pattern="Abbrev + ZIP"
                )

    def _strategy_court_system_clues(self, text: str):
        """Strategy 3b: Infer state from highly specific court system phrases."""
        text_upper = text.upper()

        # Virginia: General District Court / Warrant in Debt are Virginia-specific nomenclature.
        if "GENERAL DISTRICT COURT" in text_upper or "WARRANT IN DEBT" in text_upper:
            self._add_candidate(
                value="Virginia",
                score=75,
                strategy=StrategyType.ANCHOR,
                position=text_upper.find("GENERAL DISTRICT COURT") if "GENERAL DISTRICT COURT" in text_upper else text_upper.find("WARRANT IN DEBT"),
                zone="header",
                pattern="Court system clue"
            )

        # Arizona: Maricopa County Justice Courts branding is Arizona-specific.
        if "JUSTICE COURTS OF MARICOPA" in text_upper or "MARICOPA COUNTY JUSTICE COURTS" in text_upper:
            self._add_candidate(
                value="Arizona",
                score=70,
                strategy=StrategyType.ANCHOR,
                position=text_upper.find("MARICOPA") if "MARICOPA" in text_upper else 0,
                zone="header",
                pattern="Court system clue"
            )
    
    def _normalize_for_voting(self, value: Any) -> str:
        """Normalize state name for voting."""
        if value is None:
            return ""
        return str(value).title().strip()

