"""
Case number extractor - extracts case/docket numbers from legal documents.

Strategies:
1. Labeled patterns (CASE NO.:, DOCKET NO.:, etc.)
2. Jurisdiction-specific patterns based on detected state
3. Generic case number patterns
4. Header position extraction
"""

import re
from typing import Optional, Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from extractors.base import BaseExtractor, ExtractionResult, StrategyType
from config.patterns import get_patterns_for_state, GENERIC_CASE_PATTERNS
from config.negative_patterns import is_negative_case_number, has_negative_case_context


class CaseNumberExtractor(BaseExtractor):
    """
    Extracts case/docket number from legal documents.
    
    Uses jurisdiction-specific patterns when state is known,
    falls back to generic patterns otherwise.
    """
    
    field_name = "case_number"
    
    # Labels that precede case numbers
    CASE_LABELS = [
        r'CASE\s*(?:NO\.?|NUMBER|#)\s*:?\s*',
        r'CIVIL\s+(?:ACTION\s+)?(?:NO\.?|NUMBER|#)\s*:?\s*',
        r'DOCKET\s*(?:NO\.?|NUMBER|#)\s*:?\s*',
        r'FILE\s*(?:NO\.?|NUMBER|#)\s*:?\s*',
        r'INDEX\s*(?:NO\.?|NUMBER|#)\s*:?\s*',
        r'CAUSE\s*(?:NO\.?|NUMBER|#)\s*:?\s*',
        r'CLERK\s+CASE\s*(?:NO\.?|#)\s*:?\s*',
        r'UCN\s*:?\s*',
    ]
    
    def extract(self, text: str, zones: Optional[Any] = None,
                context: Optional[dict] = None) -> ExtractionResult:
        """Extract case number from document text."""
        self.reset()
        
        # Get state from context for jurisdiction-specific patterns
        state = context.get('state') if context else None
        
        # Get header zone if available
        header_text = text[:3000]
        if zones and hasattr(zones, 'header_zone'):
            header_text = zones.header_zone or header_text
        
        # Strategy 1: Labeled patterns (highest priority)
        self._strategy_labeled(header_text)
        
        # Strategy 2: Jurisdiction-specific patterns
        if state:
            self._strategy_jurisdiction(header_text, state)
        
        # Strategy 3: Generic case number patterns
        self._strategy_generic(header_text)
        
        # Strategy 4: Structural (alphanumeric in header)
        self._strategy_structural(header_text)
        
        # Ensemble vote
        best_value, score, agreement = self._ensemble_vote()
        
        # Final validation
        warnings = []
        if best_value:
            if is_negative_case_number(best_value):
                # If best candidate is actually invalid, find next best
                warnings.append(f"Initially selected '{best_value}' appears invalid")
                self.candidates = [c for c in self.candidates 
                                   if not is_negative_case_number(c.value)]
                best_value, score, agreement = self._ensemble_vote()
        
        return self._create_result(
            value=best_value,
            score=score,
            strategies_agreed=agreement,
            zone="header",
            zone_correct=True,
            warnings=warnings
        )
    
    def _strategy_labeled(self, text: str):
        """Strategy 1: Extract case numbers after explicit labels."""
        for label_pattern in self.CASE_LABELS:
            # Build pattern: label followed by case number (more restrictive)
            # Case numbers typically end at newline, comma, or next word
            # Allow dots for suffixes like .00, and slightly longer captures for portal formats.
            full_pattern = label_pattern + r'([A-Z0-9][A-Z0-9\-/:.]{4,45})(?:\s*\n|\s*$|\s+[A-Z][a-z]|\s*,)'
            
            for match in re.finditer(full_pattern, text, re.IGNORECASE):
                case_num = match.group(1).strip()
                case_num = self._clean_case_number(case_num)
                
                if self._is_valid_case_number(case_num, text, match.start()):
                    self._add_candidate(
                        value=case_num,
                        # Make explicit labeled matches dominate weaker structural/generic matches.
                        score=130,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="header",
                        pattern=label_pattern.strip(),
                        context=match.group(0)[:50]
                    )
    
    def _strategy_jurisdiction(self, text: str, state: str):
        """Strategy 2: Use jurisdiction-specific patterns."""
        patterns = get_patterns_for_state(state)
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                case_num = match.group(0)
                # If pattern has a group, use it
                if match.lastindex and match.lastindex >= 1:
                    case_num = match.group(1)
                
                case_num = self._clean_case_number(case_num)
                
                if self._is_valid_case_number(case_num, text, match.start()):
                    # Higher score for jurisdiction match
                    self._add_candidate(
                        value=case_num,
                        score=110,
                        strategy=StrategyType.JURISDICTION,
                        position=match.start(),
                        zone="header",
                        pattern=f"{state} pattern",
                        context=text[max(0, match.start()-10):match.end()+10]
                    )
    
    def _strategy_generic(self, text: str):
        """Strategy 3: Use generic case number patterns."""
        for pattern in GENERIC_CASE_PATTERNS:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                case_num = match.group(0)
                if match.lastindex and match.lastindex >= 1:
                    case_num = match.group(1)
                
                case_num = self._clean_case_number(case_num)
                
                if self._is_valid_case_number(case_num, text, match.start()):
                    self._add_candidate(
                        value=case_num,
                        score=40,
                        strategy=StrategyType.FALLBACK,
                        position=match.start(),
                        zone="header",
                        pattern="Generic pattern",
                        context=text[max(0, match.start()-10):match.end()+10]
                    )
    
    def _strategy_structural(self, text: str):
        """Strategy 4: Look for case number-like strings in header position."""
        # Look for alphanumeric patterns that look like case numbers
        # in the first 30 lines
        lines = text.split('\n')[:30]
        
        case_pattern = r'\b([A-Z]{2,5}[-\s]?\d{2,4}[-\s]?\d{4,8}[A-Z]?)\b'
        
        position = 0
        for line in lines:
            for match in re.finditer(case_pattern, line):
                case_num = match.group(1)
                case_num = self._clean_case_number(case_num)
                
                if self._is_valid_case_number(case_num, text, position + match.start()):
                    # Lower score for structural-only match
                    self._add_candidate(
                        value=case_num,
                        score=35,
                        strategy=StrategyType.STRUCTURAL,
                        position=position + match.start(),
                        zone="header",
                        pattern="Header structure"
                    )
            position += len(line) + 1
    
    def _clean_case_number(self, case_num: str) -> str:
        """Clean and normalize case number."""
        if not case_num:
            return ""
        
        # Strip whitespace
        case_num = case_num.strip()
        
        # Remove trailing punctuation
        case_num = re.sub(r'[.,;:]+$', '', case_num)
        
        # Collapse internal spaces
        case_num = re.sub(r'\s+', ' ', case_num)
        
        # Uppercase
        case_num = case_num.upper()
        
        return case_num
    
    def _is_valid_case_number(self, case_num: str, text: str, position: int) -> bool:
        """Validate that this looks like a real case number."""
        if not case_num:
            return False
        
        # Length check - be more permissive
        if len(case_num) < 5 or len(case_num) > 45:
            return False
        
        # Must contain at least one digit
        if not re.search(r'\d', case_num):
            return False
        
        # Must contain at least one letter OR be numeric with dashes
        if not re.search(r'[a-zA-Z]', case_num) and not re.search(r'\d+-\d+', case_num):
            return False
        
        # Check negative patterns (phone, zip, dates, etc.)
        if is_negative_case_number(case_num):
            return False
        
        # Context check is optional - don't use it for labeled patterns
        # as the label itself provides context
        
        return True
    
    def _normalize_for_voting(self, value: Any) -> str:
        """Normalize case number for voting comparison."""
        if value is None:
            return ""
        
        # Remove all whitespace and normalize
        normalized = re.sub(r'\s+', '', str(value).upper())
        
        # Remove common separators for comparison
        normalized = re.sub(r'[-/.:]+', '', normalized)
        
        return normalized

