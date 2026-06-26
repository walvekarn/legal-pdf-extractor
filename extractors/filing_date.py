"""
Filing date extractor - extracts the official filing date from legal documents.

Strategies:
1. E-FILED/FILED stamp patterns
2. Filing Date: label patterns
3. Date in header with filing context
4. First date in document
"""

import re
from datetime import datetime
from typing import Optional, Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from extractors.base import BaseExtractor, ExtractionResult, StrategyType
from config.negative_patterns import is_negative_date_context


class FilingDateExtractor(BaseExtractor):
    """
    Extracts filing date from legal documents.
    
    Returns date in MM/DD/YYYY format.
    Distinguishes filing dates from service dates, trial dates, etc.
    """
    
    field_name = "filing_date"
    
    # Date formats to try
    DATE_PATTERNS = [
        # MM/DD/YYYY, M/D/YYYY
        (r'(\d{1,2})/(\d{1,2})/(\d{4})', 'MDY'),
        # MM-DD-YYYY
        (r'(\d{1,2})-(\d{1,2})-(\d{4})', 'MDY'),
        # YYYY-MM-DD
        (r'(\d{4})-(\d{2})-(\d{2})', 'YMD'),
        # Month DD, YYYY
        (r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s*(\d{4})', 'MONTH'),
        # DD Month YYYY
        (r'(\d{1,2})(?:st|nd|rd|th)?\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})', 'DAY_MONTH'),
    ]
    
    # Months for parsing
    MONTHS = {
        'january': 1, 'february': 2, 'march': 3, 'april': 4,
        'may': 5, 'june': 6, 'july': 7, 'august': 8,
        'september': 9, 'october': 10, 'november': 11, 'december': 12
    }
    
    def extract(self, text: str, zones: Optional[Any] = None,
                context: Optional[dict] = None) -> ExtractionResult:
        """Extract filing date from document text."""
        self.reset()
        
        # Strategy 1: E-FILED/FILED stamp patterns (highest priority)
        self._strategy_filed_stamp(text)
        
        # Strategy 2: Filing Date label
        self._strategy_filing_label(text)
        
        # Strategy 3: Date in header with filing context
        self._strategy_header_date(text, zones)
        
        # Strategy 4: Date near "filed" keyword
        self._strategy_filed_keyword(text)
        
        # Ensemble vote
        best_value, score, agreement = self._ensemble_vote()
        
        # Validate date
        warnings = []
        if best_value:
            if not self._is_valid_date(best_value):
                warnings.append(f"Date '{best_value}' may be invalid")
        
        return self._create_result(
            value=best_value,
            score=score,
            strategies_agreed=agreement,
            zone="stamp" if best_value else "unknown",
            zone_correct=True,
            warnings=warnings
        )
    
    def _strategy_filed_stamp(self, text: str):
        """Strategy 1: Extract from FILED/E-FILED stamps."""
        stamp_patterns = [
            # E-FILED with date
            r'(?:E-?FILED|ELECTRONICALLY\s+FILED)[^\n]*?(\d{1,2}/\d{1,2}/\d{4})',
            r'(?:E-?FILED|ELECTRONICALLY\s+FILED)[^\n]*?(\d{1,2}-\d{1,2}-\d{4})',
            r'(?:E-?FILED|ELECTRONICALLY\s+FILED)\s*[:\-]?\s*(\d{1,2}/\d{1,2}/\d{4})',
            
            # FILED followed by date
            r'\bFILED\s*\n\s*(\d{1,2}/\d{1,2}/\d{4})',
            r'\bFILED\s+(\d{1,2}/\d{1,2}/\d{4})',
            r'\bFILED\s*[:\-]\s*(\d{1,2}/\d{1,2}/\d{4})',
            r'\bFILED\s*[:\-]\s*(\d{1,2}-\d{1,2}-\d{4})',
            
            # FILED IN OFFICE pattern
            r'FILED\s+IN\s+OFFICE[^\n]*?(\d{1,2}/\d{1,2}/\d{4})',
            
            # Time stamp pattern
            r'(?:E-?FILED|FILED)[^\n]*?(\d{1,2}/\d{1,2}/\d{4})\s+\d{1,2}:\d{2}',
            r'(?:E-?FILED|FILED)[^\n]*?(\d{1,2}/\d{1,2}/\d{4})\s+\d{1,2}:\d{2}:\d{2}',
            r'(?:E-?FILED|FILED)[^\n]*?(\d{1,2}/\d{1,2}/\d{4})\s+\d{1,2}:\d{2}(?::\d{2})?\s*(?:AM|PM)\b',
        ]
        
        for pattern in stamp_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                date_str = match.group(1)
                normalized = self._normalize_date(date_str)
                
                if normalized:
                    self._add_candidate(
                        value=normalized,
                        score=95,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="stamp",
                        pattern="FILED stamp",
                        context=match.group(0)[:50]
                    )
    
    def _strategy_filing_label(self, text: str):
        """Strategy 2: Extract from Filing Date: labels."""
        label_patterns = [
            r'Filing\s+Date[:/]?\s*(\d{1,2}/\d{1,2}/\d{4})',
            r'Filing\s+Date[:/]?\s*(\d{1,2}-\d{1,2}-\d{4})',
            r'Date\s+Filed[:/]?\s*(\d{1,2}/\d{1,2}/\d{4})',
            r'Date\s+Filed[:/]?\s*(\d{1,2}-\d{1,2}-\d{4})',
            r'Filed\s+On[:/]?\s*(\d{1,2}/\d{1,2}/\d{4})',
            r'Filed\s+On[:/]?\s*(\d{1,2}-\d{1,2}-\d{4})',
            r'Filing\s+Date/Time[:/]?\s*(\d{1,2}/\d{1,2}/\d{4})',
            r'Filing\s+Date/Time[:/]?\s*(\d{1,2}-\d{1,2}-\d{4})',
        ]
        
        for pattern in label_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                date_str = match.group(1)
                normalized = self._normalize_date(date_str)
                
                if normalized:
                    self._add_candidate(
                        value=normalized,
                        score=90,
                        strategy=StrategyType.ANCHOR,
                        position=match.start(),
                        zone="header",
                        pattern="Filing Date label",
                        context=match.group(0)[:50]
                    )
    
    def _strategy_header_date(self, text: str, zones: Optional[Any]):
        """Strategy 3: Date in header zone with filing context."""
        # Get header zone
        header_text = text[:2000]
        if zones and hasattr(zones, 'header_zone'):
            header_text = zones.header_zone or header_text
        
        # Look for dates in header
        for pattern, fmt in self.DATE_PATTERNS:
            for match in re.finditer(pattern, header_text, re.IGNORECASE):
                date_str = match.group(0)
                normalized = self._normalize_date(date_str, fmt)
                
                if normalized:
                    # Check context
                    start = max(0, match.start() - 100)
                    end = min(len(header_text), match.end() + 50)
                    context = header_text[start:end].lower()
                    
                    # Skip if negative context
                    if is_negative_date_context(context):
                        continue
                    
                    # Bonus if "filed" in context
                    score = 60
                    if 'filed' in context or 'filing' in context:
                        score = 80
                    
                    self._add_candidate(
                        value=normalized,
                        score=score,
                        strategy=StrategyType.STRUCTURAL,
                        position=match.start(),
                        zone="header",
                        pattern="Header date",
                        context=context[:50]
                    )
    
    def _strategy_filed_keyword(self, text: str):
        """Strategy 4: Date near 'filed' keyword."""
        # Find filing keyword occurrences
        filed_matches = list(re.finditer(r'\b(?:filed|e-?filed|efile|electronically\s+filed)\b', text, re.IGNORECASE))
        
        for filed_match in filed_matches:
            # Look for date within 100 chars
            start = filed_match.start()
            end = min(len(text), filed_match.end() + 150)
            context = text[start:end]
            
            # Find date in context
            date_pattern = r'(\d{1,2}/\d{1,2}/\d{4})'
            date_match = re.search(date_pattern, context)
            
            if date_match:
                date_str = date_match.group(1)
                normalized = self._normalize_date(date_str)
                
                if normalized:
                    self._add_candidate(
                        value=normalized,
                        score=70,
                        strategy=StrategyType.SEMANTIC,
                        position=start + date_match.start(),
                        zone="unknown",
                        pattern="Near 'filed'",
                        context=context[:50]
                    )
    
    def _normalize_date(self, date_str: str, fmt: str = None) -> Optional[str]:
        """Normalize date to MM/DD/YYYY format."""
        if not date_str:
            return None
        
        try:
            # Try to parse based on format hint
            if fmt == 'YMD':
                match = re.match(r'(\d{4})-(\d{2})-(\d{2})', date_str)
                if match:
                    year, month, day = match.groups()
                    return f"{month}/{day}/{year}"
            
            elif fmt == 'MONTH':
                match = re.match(
                    r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s*(\d{4})',
                    date_str, re.IGNORECASE
                )
                if match:
                    month_name, day, year = match.groups()
                    month = self.MONTHS[month_name.lower()]
                    return f"{month:02d}/{int(day):02d}/{year}"
            
            elif fmt == 'DAY_MONTH':
                match = re.match(
                    r'(\d{1,2})(?:st|nd|rd|th)?\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})',
                    date_str, re.IGNORECASE
                )
                if match:
                    day, month_name, year = match.groups()
                    month = self.MONTHS[month_name.lower()]
                    return f"{month:02d}/{int(day):02d}/{year}"
            
            # Default MDY format
            match = re.match(r'(\d{1,2})[-/](\d{1,2})[-/](\d{4})', date_str)
            if match:
                month, day, year = match.groups()
                return f"{int(month):02d}/{int(day):02d}/{year}"
            
            # Try 2-digit year
            match = re.match(r'(\d{1,2})[-/](\d{1,2})[-/](\d{2})$', date_str)
            if match:
                month, day, year = match.groups()
                year = f"20{year}" if int(year) < 50 else f"19{year}"
                return f"{int(month):02d}/{int(day):02d}/{year}"
            
        except (ValueError, AttributeError):
            pass
        
        return None
    
    def _is_valid_date(self, date_str: str) -> bool:
        """Check if date is valid and reasonable."""
        try:
            match = re.match(r'(\d{2})/(\d{2})/(\d{4})', date_str)
            if not match:
                return False
            
            month, day, year = map(int, match.groups())
            
            # Create datetime to validate
            dt = datetime(year, month, day)
            
            # Check reasonable range (1990 to next year)
            current_year = datetime.now().year
            if year < 1990 or year > current_year + 1:
                return False
            
            # Check not in future (with small buffer)
            if dt > datetime.now():
                return False
            
            return True
            
        except (ValueError, AttributeError):
            return False
    
    def _normalize_for_voting(self, value: Any) -> str:
        """Normalize date for voting comparison."""
        if value is None:
            return ""
        return str(value).strip()

