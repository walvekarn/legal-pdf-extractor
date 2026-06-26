"""
Name extractor - extracts defendant name from legal documents.

Strategies:
1. vs/versus pattern (plaintiff vs defendant)
2. Defendant: label pattern
3. Name in parties section with defendant context
4. Name after summons/citation address
5. LAST, FIRST format conversion
"""

import re
from typing import Optional, Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from extractors.base import BaseExtractor, ExtractionResult, StrategyType, title_case_smart
from config.negative_patterns import is_negative_name


class NameExtractor(BaseExtractor):
    """
    Extracts defendant name from legal documents.
    
    Returns name in "First Middle Last Suffix" format.
    Handles LAST, FIRST conversions and suffix preservation.
    """
    
    field_name = "defendant_name"
    
    # Suffixes to preserve
    SUFFIXES = ['Jr', 'Jr.', 'Sr', 'Sr.', 'II', 'III', 'IV', 'V', 'Esq', 'MD', 'PhD']
    
    # Words that indicate defendant
    DEFENDANT_KEYWORDS = ['defendant', 'defendants', 'debtor', 'debtors', 
                          'respondent', 'appellee']
    
    def extract(self, text: str, zones: Optional[Any] = None,
                context: Optional[dict] = None) -> ExtractionResult:
        """Extract defendant name from document text."""
        self.reset()
        
        # Get parties zone if available
        parties_text = text[:5000]
        if zones and hasattr(zones, 'parties_zone'):
            parties_text = zones.parties_zone or parties_text
        
        # Strategy 1: vs/versus pattern
        self._strategy_vs_pattern(text)
        
        # Strategy 2: Defendant: label
        self._strategy_defendant_label(text)
        
        # Strategy 3: Name after defendant keyword
        self._strategy_defendant_keyword(parties_text)
        
        # Strategy 4: Summons address extraction
        self._strategy_summons_address(text)
        
        # Strategy 5: Case style parsing
        self._strategy_case_style(text)

        # Strategy 6: Defendant NAME in body paragraphs
        self._strategy_defendant_in_body(text)

        # Strategy 7: Portal/table formats (Defendant Information blocks)
        self._strategy_defendant_information_block(text)
        
        # Ensemble vote
        best_value, score, agreement = self._ensemble_vote()
        
        # Clean and format the name
        if best_value:
            best_value = self._format_name(best_value)
        
        # Final validation
        warnings = []
        if best_value and is_negative_name(best_value):
            warnings.append(f"Name '{best_value}' may not be a defendant name")
        
        return self._create_result(
            value=best_value,
            score=score,
            strategies_agreed=agreement,
            zone="parties",
            zone_correct=True,
            warnings=warnings
        )
    
    def _strategy_vs_pattern(self, text: str):
        """Strategy 1: Extract name from vs/versus pattern."""
        # Look for patterns like "Plaintiff vs. DEFENDANT NAME"
        patterns = [
            # Standard vs patterns
            r'vs\.?\s+([A-Z][A-Z\s,.\-\']{2,40}?)(?:\s*,?\s*(?:Defendant|et\s+al|and)|\s*\n\s*\n)',
            r'v\.\s+([A-Z][A-Z\s,.\-\']{2,40}?)(?:\s*,?\s*(?:Defendant|et\s+al|and)|\s*\n\s*\n)',
            r'versus\s+([A-Z][A-Z\s,.\-\']{2,40}?)(?:\s*,?\s*(?:Defendant|et\s+al|and)|\s*\n\s*\n)',
            r'-against-\s*\n?\s*([A-Z][A-Z\s,.\-\']{2,40}?)(?:\s*,?\s*(?:Defendant|et\s+al|and)|\s*\n)',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE):
                name = match.group(1).strip()
                name = self._clean_raw_name(name)
                
                if self._is_valid_name(name):
                    self._add_candidate(
                        value=name,
                        score=85,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="parties",
                        pattern="vs. pattern",
                        context=match.group(0)[:60]
                    )
    
    def _strategy_defendant_label(self, text: str):
        """Strategy 2: Extract name from Defendant: label."""
        patterns = [
            r'Defendant[s]?\s*:\s*([A-Z][A-Za-z\s,.\-\']{2,40})',
            r'Defendant[s]?\s*\n\s*([A-Z][A-Za-z\s,.\-\']{2,40})',
            r'DEFENDANT[S]?\s*:\s*([A-Z][A-Za-z\s,.\-\']{2,40})',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                name = match.group(1).strip()
                name = self._clean_raw_name(name)
                
                if self._is_valid_name(name):
                    self._add_candidate(
                        value=name,
                        score=90,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="parties",
                        pattern="Defendant: label",
                        context=match.group(0)[:60]
                    )
    
    def _strategy_defendant_keyword(self, text: str):
        """Strategy 3: Name near defendant keyword in parties section."""
        for keyword in self.DEFENDANT_KEYWORDS:
            pattern = rf'\b{keyword}\b'
            for match in re.finditer(pattern, text, re.IGNORECASE):
                # Look backwards for name (name usually comes before "Defendant")
                start = max(0, match.start() - 100)
                context = text[start:match.start()]
                
                # Find capitalized name-like pattern
                name_pattern = r'([A-Z][A-Z\s,.\-\']+?)(?:\s*,?\s*$)'
                name_match = re.search(name_pattern, context, re.MULTILINE)
                
                if name_match:
                    name = name_match.group(1).strip()
                    name = self._clean_raw_name(name)
                    
                    if self._is_valid_name(name):
                        self._add_candidate(
                            value=name,
                            score=75,
                            strategy=StrategyType.SEMANTIC,
                            position=start + name_match.start(),
                            zone="parties",
                            pattern=f"Before {keyword}",
                            context=context[-40:]
                        )
    
    def _strategy_summons_address(self, text: str):
        """Strategy 4: Extract name from summons address block."""
        # Look for "SUMMONS" followed by name and address
        summons_pattern = r'SUMMONS[^\n]*\n+([A-Z][A-Za-z\s,.\-\']+)\n+\d+\s+[A-Z]'
        
        for match in re.finditer(summons_pattern, text, re.IGNORECASE):
            name = match.group(1).strip()
            name = self._clean_raw_name(name)
            
            if self._is_valid_name(name):
                self._add_candidate(
                    value=name,
                    score=80,
                    strategy=StrategyType.STRUCTURAL,
                    position=match.start(),
                    zone="body",
                    pattern="Summons address",
                    context=match.group(0)[:60]
                )
    
    def _strategy_case_style(self, text: str):
        """Strategy 5: Parse case style for defendant name."""
        # Pattern: "Plaintiff Name vs Defendant Name"
        style_pattern = r'Case\s+Style\s*:\s*[^v]+(?:vs?\.?|versus)\s+([A-Za-z\s,.\-\']+?)(?:\s+Defendant|\s*$)'
        
        for match in re.finditer(style_pattern, text, re.IGNORECASE):
            name = match.group(1).strip()
            name = self._clean_raw_name(name)
            
            if self._is_valid_name(name):
                self._add_candidate(
                    value=name,
                    score=85,
                    strategy=StrategyType.ANCHOR,
                    position=match.start(),
                    zone="header",
                    pattern="Case style",
                    context=match.group(0)[:60]
                )
    
    def _clean_raw_name(self, name: str) -> str:
        """Initial cleaning of raw extracted name."""
        if not name:
            return ""
        
        # Strip whitespace
        name = name.strip()
        
        # Remove common suffixes that aren't name suffixes
        name = re.sub(r',?\s*(?:Defendant|Debtor|Respondent|et\s+al).*$', '', name, flags=re.IGNORECASE)

        # Remove DOE/DOES clauses often appended to defendant names.
        # Important: do NOT remove the legitimate surname "Doe".
        name = re.sub(r'\bDOES\b.*$', '', name, flags=re.IGNORECASE)
        name = re.sub(r'\bDOE\s+\d+\s+TO\s+\d+\b.*$', '', name, flags=re.IGNORECASE)
        name = re.sub(r'\bDOE\s+\d+\b.*$', '', name, flags=re.IGNORECASE)

        # Remove trailing descriptors (common in captions)
        name = re.sub(r',\s*an\s+individual\b.*$', '', name, flags=re.IGNORECASE)
        name = re.sub(r',\s*individually\b.*$', '', name, flags=re.IGNORECASE)
        name = re.sub(r',\s*husband\s+and\s+wife\b.*$', '', name, flags=re.IGNORECASE)
        name = re.sub(r',\s*husband\s+and\s+wife,.*$', '', name, flags=re.IGNORECASE)
        
        # Remove leading/trailing punctuation
        name = re.sub(r'^[,.\s]+|[,.\s]+$', '', name)
        
        # Collapse whitespace
        name = re.sub(r'\s+', ' ', name)
        
        return name

    def _strategy_defendant_in_body(self, text: str):
        """Strategy 6: Extract name from 'Defendant NAME' patterns in body."""
        verb_stops = [
            'made', 'owes', 'owed', 'is', 'was', 'were', 'are', 'has', 'have',
            'obtained', 'entered', 'proceeded', 'defaulted', 'failed', 'residing'
        ]
        # Common stopwords that indicate we captured prose, not a name
        non_name_starts = {'for', 'to', 'the', 'a', 'an', 'of', 'in', 'on', 'by', 'as', 'and', 'or'}
        patterns = [
            r'\bDefendant\b\s+([A-Z][A-Z\s,.\-\']{2,60}?)(?:\s+(?:obtained|was|is|entered|proceeded|made|owes|owed|failed|defaulted|residing)|,|\n)',
            r'\bDefendant[s]?\b\s+([A-Z][A-Z\s,.\-\']{2,60}?)(?:\s+(?:obtained|were|are|residing|made|owes|owed|failed|defaulted)|,|\n)',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE):
                name = match.group(1).strip()
                name = self._clean_raw_name(name)

                # Reject if it starts with a verb (common when no name follows "Defendant")
                first = (name.split() or [""])[0].lower()
                if first in verb_stops:
                    continue
                # Reject if it starts with common stopwords (prose like "Defendant for the payment...")
                if first in non_name_starts:
                    continue
                
                if self._is_valid_name(name):
                    self._add_candidate(
                        value=name,
                        score=80,
                        strategy=StrategyType.SEMANTIC,
                        position=match.start(),
                        zone="body",
                        pattern="Defendant NAME in body",
                        context=match.group(0)[:60]
                    )

    def _strategy_defendant_information_block(self, text: str):
        """Strategy 7: Extract name from portal-style 'Defendant Information' tables/blocks."""
        patterns = [
            # Multi-line table: Defendant Information ... Name ... <VALUE>
            r'Defendant\s+Information[\s\S]{0,300}?\bName\b\s*(?:DBA/TA|Address|Judgment|Attorney)?\s*\n\s*([A-Z][A-Z\s,.\-\']{2,60})',
            # Single-line variants
            r'Defendant\s+Information[\s\S]{0,120}?\bName\b\s+([A-Z][A-Z\s,.\-\']{2,60})',
        ]

        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                name = match.group(1).strip()
                name = self._clean_raw_name(name)
                if self._is_valid_name(name):
                    self._add_candidate(
                        value=name,
                        score=85,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="body",
                        pattern="Defendant Information block",
                        context=match.group(0)[:60]
                    )
    
    def _format_name(self, name: str) -> str:
        """
        Format name to standard "First Middle Last Suffix" format.
        Handles LAST, FIRST MIDDLE conversion.
        """
        if not name:
            return ""
        
        # Check for LAST, FIRST format
        comma_match = re.match(r'^([A-Za-z\-\']+),\s*(.+)$', name.strip())
        
        if comma_match:
            last_name = comma_match.group(1)
            first_middle = comma_match.group(2)
            
            # Check for suffix at end of first_middle
            suffix = ""
            for suf in self.SUFFIXES:
                if first_middle.upper().endswith(' ' + suf.upper()) or \
                   first_middle.upper().endswith(' ' + suf.upper().rstrip('.')):
                    suffix = suf
                    first_middle = first_middle[:-(len(suf)+1)].strip()
                    break
            
            # Reconstruct as FIRST MIDDLE LAST SUFFIX
            name = f"{first_middle} {last_name}"
            if suffix:
                name += f" {suffix}"
        
        # Apply smart title case
        name = title_case_smart(name)
        
        return name.strip()
    
    def _is_valid_name(self, name: str) -> bool:
        """Check if this looks like a valid person name."""
        if not name:
            return False
        
        # Length check
        if len(name) < 3 or len(name) > 60:
            return False
        
        # Must have at least one letter
        if not re.search(r'[a-zA-Z]', name):
            return False
        
        # Should have at least two "words"
        parts = name.split()
        if len(parts) < 2:
            return False
        
        # Check against negative patterns
        if is_negative_name(name):
            return False
        
        return True
    
    def _normalize_for_voting(self, value: Any) -> str:
        """Normalize name for voting comparison."""
        if value is None:
            return ""
        
        # Format first, then normalize
        formatted = self._format_name(str(value))
        
        # Uppercase, remove punctuation
        normalized = formatted.upper()
        normalized = re.sub(r'[,.\-\']+', '', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized

