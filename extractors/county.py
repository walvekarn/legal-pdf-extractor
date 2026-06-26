"""
County extractor - extracts county/parish names from legal documents.

Strategies:
1. COUNTY OF pattern
2. IN AND FOR [County] COUNTY pattern
3. Parish pattern (Louisiana)
4. Header structure parsing
"""

import re
from typing import Optional, Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from extractors.base import BaseExtractor, ExtractionResult, StrategyType, title_case_smart
from config.state_maps import uses_parish, is_valid_county_for_state, INDEPENDENT_CITIES


class CountyExtractor(BaseExtractor):
    """
    Extracts county name from legal documents.
    
    Returns county name without "County" suffix.
    Handles Louisiana parishes and independent cities.
    """
    
    field_name = "county"
    
    def extract(self, text: str, zones: Optional[Any] = None,
                context: Optional[dict] = None) -> ExtractionResult:
        """Extract county from document text."""
        self.reset()
        
        # Get state from context for validation
        state = context.get('state') if context else None
        
        # Get header zone if available
        header_text = text[:3000]
        if zones and hasattr(zones, 'header_zone'):
            header_text = zones.header_zone or header_text
        
        # Strategy 1: COUNTY OF pattern
        self._strategy_county_of(header_text, state)
        
        # Strategy 2: IN AND FOR pattern
        self._strategy_in_and_for(header_text, state)
        
        # Strategy 3: Parish pattern (Louisiana)
        self._strategy_parish(header_text, state)
        
        # Strategy 4: [Name] County pattern
        self._strategy_name_county(header_text, state)
        
        # Strategy 5: Independent cities (Virginia, etc.)
        self._strategy_independent_cities(header_text, state)
        
        # Ensemble vote
        best_value, score, agreement = self._ensemble_vote()
        
        # Clean up the value
        if best_value:
            best_value = self._clean_county_name(best_value)
        
        return self._create_result(
            value=best_value,
            score=score,
            strategies_agreed=agreement,
            zone="header",
            zone_correct=True
        )
    
    def _strategy_county_of(self, text: str, state: Optional[str]):
        """Strategy 1: Match 'COUNTY OF [Name]' pattern."""
        patterns = [
            r'COUNTY\s+OF\s+([A-Z][A-Za-z\s\-\']+?)(?:\s*,|\s*\n|\s+STATE|\s+COURT)',
            r'COUNTY\s+OF\s+([A-Z][A-Za-z\s\-\']+?)(?:\s|$)',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                county_name = match.group(1).strip()
                county_name = self._clean_county_name(county_name)
                
                if self._is_valid_county(county_name, state):
                    self._add_candidate(
                        value=county_name,
                        score=85,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="header",
                        pattern="COUNTY OF"
                    )
    
    def _strategy_in_and_for(self, text: str, state: Optional[str]):
        """Strategy 2: Match 'IN AND FOR [Name] COUNTY' pattern."""
        pattern = r'IN\s+AND\s+FOR\s+([A-Z][A-Za-z\s\-\']+?)\s+COUNTY'
        
        for match in re.finditer(pattern, text, re.IGNORECASE):
            county_name = match.group(1).strip()
            county_name = self._clean_county_name(county_name)
            
            if self._is_valid_county(county_name, state):
                self._add_candidate(
                    value=county_name,
                    score=90,
                    strategy=StrategyType.ANCHOR,
                    position=match.start(),
                    zone="header",
                    pattern="IN AND FOR [County] COUNTY"
                )
    
    def _strategy_parish(self, text: str, state: Optional[str]):
        """Strategy 3: Match Louisiana parish patterns."""
        # Only if state is Louisiana or unknown
        if state and state != 'Louisiana':
            return
        
        patterns = [
            r'PARISH\s+OF\s+([A-Z][A-Za-z\s\-\']+?)(?:\s*,|\s*\n|\s+STATE|\s+COURT)',
            r'IN\s+AND\s+FOR\s+([A-Z][A-Za-z\s\-\']+?)\s+PARISH',
            r'([A-Z][A-Za-z\s\-\']+?)\s+PARISH\s*,?\s*LOUISIANA',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                parish_name = match.group(1).strip()
                parish_name = self._clean_county_name(parish_name)
                
                self._add_candidate(
                    value=parish_name,
                    score=90,
                    strategy=StrategyType.ANCHOR,
                    position=match.start(),
                    zone="header",
                    pattern="PARISH pattern"
                )
    
    def _strategy_name_county(self, text: str, state: Optional[str]):
        """Strategy 4: Match '[Name] County' pattern."""
        pattern = r'\b([A-Z][A-Za-z\s\-\']{2,25})\s+County\b'
        
        for match in re.finditer(pattern, text, re.IGNORECASE):
            county_name = match.group(1).strip()
            county_name = self._clean_county_name(county_name)
            
            # Skip if it looks like part of a phrase
            if county_name.lower() in ['the', 'said', 'this', 'that', 'such']:
                continue
            
            if self._is_valid_county(county_name, state):
                # Lower score - less specific pattern
                self._add_candidate(
                    value=county_name,
                    score=70,
                    strategy=StrategyType.STRUCTURAL,
                    position=match.start(),
                    zone="header",
                    pattern="[Name] County"
                )
    
    def _strategy_independent_cities(self, text: str, state: Optional[str]):
        """Strategy 5: Match independent cities (Virginia, Maryland, etc.)."""
        # Check all states with independent cities
        for city_state, cities in INDEPENDENT_CITIES.items():
            # Only check if state matches or is unknown
            if state and state != city_state:
                continue
            
            for city in cities:
                pattern = r'\b' + re.escape(city) + r'\b'
                match = re.search(pattern, text, re.IGNORECASE)
                
                if match:
                    # Verify it's in court context
                    start = max(0, match.start() - 100)
                    end = min(len(text), match.end() + 100)
                    context = text[start:end].upper()
                    
                    if any(word in context for word in ['COURT', 'JUDICIAL', 'DISTRICT']):
                        self._add_candidate(
                            value=city,
                            score=75,
                            strategy=StrategyType.SEMANTIC,
                            position=match.start(),
                            zone="header",
                            pattern=f"Independent city: {city}"
                        )
    
    def _clean_county_name(self, name: str) -> str:
        """Clean and normalize county name."""
        if not name:
            return ""

        # If OCR captured extra words like "Court Intake From Lee", keep the last plausible segment
        lowered = name.lower()
        for sep in [' from ', ' of ']:
            if sep in lowered:
                name = name.split(sep)[-1]
                lowered = name.lower()
                break
        
        # Remove common suffixes
        name = re.sub(r'\s+County\s*$', '', name, flags=re.IGNORECASE)
        name = re.sub(r'\s+Parish\s*$', '', name, flags=re.IGNORECASE)
        
        # Title case
        name = title_case_smart(name.strip())
        
        return name
    
    def _is_valid_county(self, county: str, state: Optional[str]) -> bool:
        """Check if county name is valid."""
        if not county:
            return False
        
        # Length check
        if len(county) < 3 or len(county) > 30:
            return False
        
        # Blacklist check
        blacklist = ['the', 'state', 'court', 'district', 'circuit', 'superior',
                     'justice', 'municipal', 'civil', 'criminal', 'division']
        if county.lower() in blacklist:
            return False
        
        # If we have a state, validate against known counties
        if state:
            return is_valid_county_for_state(county, state)
        
        return True
    
    def _normalize_for_voting(self, value: Any) -> str:
        """Normalize county name for voting."""
        if value is None:
            return ""
        cleaned = self._clean_county_name(str(value))
        return cleaned.upper()

