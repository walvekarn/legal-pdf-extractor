"""
Document zone detection for legal documents.

Segments documents into semantic zones:
- Header Zone: Court name, case number, jurisdiction info
- Parties Zone: Plaintiff vs Defendant section
- Body Zone: Claims, amounts, allegations
- Stamp Zone: Filing stamps, clerk stamps, dates
"""

import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class DocumentZones:
    """Container for detected document zones with character positions."""
    
    # Full text
    full_text: str
    
    # Zone boundaries (start, end character positions)
    header_start: int = 0
    header_end: int = 0
    parties_start: int = 0
    parties_end: int = 0
    body_start: int = 0
    body_end: int = 0
    stamp_positions: list = field(default_factory=list)  # List of (start, end) tuples
    
    @property
    def header_zone(self) -> str:
        """Get header zone text."""
        return self.full_text[self.header_start:self.header_end]
    
    @property
    def parties_zone(self) -> str:
        """Get parties zone text."""
        return self.full_text[self.parties_start:self.parties_end]
    
    @property
    def body_zone(self) -> str:
        """Get body zone text."""
        return self.full_text[self.body_start:self.body_end]
    
    def get_stamp_zones(self) -> list[str]:
        """Get all stamp zone texts."""
        return [self.full_text[start:end] for start, end in self.stamp_positions]
    
    def is_in_header(self, position: int) -> bool:
        """Check if position is in header zone."""
        return self.header_start <= position < self.header_end
    
    def is_in_parties(self, position: int) -> bool:
        """Check if position is in parties zone."""
        return self.parties_start <= position < self.parties_end
    
    def is_in_body(self, position: int) -> bool:
        """Check if position is in body zone."""
        return self.body_start <= position < self.body_end
    
    def is_in_stamp(self, position: int) -> bool:
        """Check if position is in any stamp zone."""
        return any(start <= position < end for start, end in self.stamp_positions)


class ZoneDetector:
    """
    Detects semantic zones in legal documents.
    
    Legal documents typically have:
    1. Header: Court name, jurisdiction, case number (first ~20-30 lines)
    2. Parties: Plaintiff vs Defendant section
    3. Body: Claims, allegations, amounts
    4. Stamps: FILED, E-FILED stamps with dates (can appear anywhere)
    """
    
    # Patterns that indicate vs/parties section
    VS_PATTERNS = [
        r'\bvs\.?\s',
        r'\bv\.\s',
        r'-against-',
        r'\bVERSUS\b',
    ]
    
    # Patterns that indicate header section
    HEADER_MARKERS = [
        r'IN\s+THE\s+(?:SUPERIOR|DISTRICT|CIRCUIT|COUNTY|JUSTICE)\s+COURT',
        r'STATE\s+OF\s+[A-Z]+',
        r'COUNTY\s+OF\s+[A-Z]+',
        r'COMMONWEALTH\s+OF\s+[A-Z]+',
        r'JUDICIAL\s+(?:DISTRICT|CIRCUIT)',
        r'CIVIL\s+(?:DIVISION|ACTION)',
    ]
    
    # Patterns that indicate filing stamps
    STAMP_PATTERNS = [
        r'FILED\s*\n.*?\d{1,2}/\d{1,2}/\d{4}',
        r'ELECTRONICALLY\s+FILED.*?\d{1,2}/\d{1,2}/\d{4}',
        r'E-?FILED.*?\d{4}',
        r'Filing\s+Date/Time:.*?\d{1,2}/\d{1,2}/\d{4}',
        r'Date\s+Filed:.*?\d{1,2}/\d{1,2}/\d{4}',
        r'FILED\s+IN\s+OFFICE.*?\d{4}',
        r'EFILED\s+IN\s+OFFICE.*?\d{4}',
    ]
    
    # Patterns that indicate body/claims section
    BODY_MARKERS = [
        r'COMPLAINT',
        r'PETITION',
        r'STATEMENT\s+OF\s+CLAIM',
        r'NOW\s+COMES',
        r'Plaintiff\s+(?:complains|alleges|claims)',
        r'COUNT\s+(?:ONE|I|1)',
        r'WHEREFORE',
    ]
    
    def __init__(self):
        """Initialize zone detector with compiled patterns."""
        self.vs_regex = re.compile('|'.join(self.VS_PATTERNS), re.IGNORECASE)
        self.header_regex = re.compile('|'.join(self.HEADER_MARKERS), re.IGNORECASE)
        self.body_regex = re.compile('|'.join(self.BODY_MARKERS), re.IGNORECASE)
        self.stamp_regexes = [re.compile(p, re.IGNORECASE | re.DOTALL) for p in self.STAMP_PATTERNS]
    
    def detect_zones(self, text: str) -> DocumentZones:
        """
        Detect all zones in a legal document.
        
        Args:
            text: Full document text
            
        Returns:
            DocumentZones object with zone boundaries
        """
        zones = DocumentZones(full_text=text)
        
        # Find vs/parties position
        vs_match = self.vs_regex.search(text)
        vs_position = vs_match.start() if vs_match else len(text) // 3
        
        # Detect header zone (start to vs section)
        zones.header_start = 0
        zones.header_end = min(vs_position, self._find_header_end(text))
        
        # Detect parties zone (around vs section)
        zones.parties_start = max(0, vs_position - 300)
        zones.parties_end = min(len(text), vs_position + 400)
        
        # Detect body zone (after parties to end)
        body_start = self._find_body_start(text, zones.parties_end)
        zones.body_start = body_start if body_start else zones.parties_end
        zones.body_end = len(text)
        
        # Detect stamp zones (can be anywhere)
        zones.stamp_positions = self._find_stamp_positions(text)
        
        return zones
    
    def _find_header_end(self, text: str) -> int:
        """Find where header section ends."""
        # Look for first ~3000 characters or until body marker
        search_text = text[:3000]
        
        # Find body marker
        body_match = self.body_regex.search(search_text)
        if body_match:
            return body_match.start()
        
        # Default to first third of search area
        return len(search_text)
    
    def _find_body_start(self, text: str, after_position: int) -> Optional[int]:
        """Find where body/claims section starts."""
        search_text = text[after_position:]
        
        body_match = self.body_regex.search(search_text)
        if body_match:
            return after_position + body_match.start()
        
        return None
    
    def _find_stamp_positions(self, text: str) -> list[tuple[int, int]]:
        """Find all filing stamp positions."""
        positions = []
        
        for regex in self.stamp_regexes:
            for match in regex.finditer(text):
                # Expand window around match
                start = max(0, match.start() - 50)
                end = min(len(text), match.end() + 100)
                positions.append((start, end))
        
        # Also look for simple FILED stamps
        filed_pattern = re.compile(r'FILED\s*\n[^\n]+\n[^\n]+', re.IGNORECASE)
        for match in filed_pattern.finditer(text):
            positions.append((match.start(), match.end()))
        
        # Merge overlapping positions
        positions = self._merge_overlapping(positions)
        
        return positions
    
    def _merge_overlapping(self, positions: list[tuple[int, int]]) -> list[tuple[int, int]]:
        """Merge overlapping position ranges."""
        if not positions:
            return []
        
        # Sort by start position
        sorted_pos = sorted(positions, key=lambda x: x[0])
        merged = [sorted_pos[0]]
        
        for start, end in sorted_pos[1:]:
            last_start, last_end = merged[-1]
            if start <= last_end:  # Overlapping
                merged[-1] = (last_start, max(last_end, end))
            else:
                merged.append((start, end))
        
        return merged
    
    def get_zone_for_position(self, zones: DocumentZones, position: int) -> str:
        """
        Determine which zone a character position belongs to.
        
        Args:
            zones: DocumentZones object
            position: Character position
            
        Returns:
            Zone name: 'header', 'parties', 'body', 'stamp', or 'unknown'
        """
        if zones.is_in_stamp(position):
            return 'stamp'
        if zones.is_in_header(position):
            return 'header'
        if zones.is_in_parties(position):
            return 'parties'
        if zones.is_in_body(position):
            return 'body'
        return 'unknown'
    
    def extract_header_text(self, text: str, max_lines: int = 30) -> str:
        """
        Extract just the header portion of a document.
        
        Args:
            text: Full document text
            max_lines: Maximum lines to consider as header
            
        Returns:
            Header text
        """
        lines = text.split('\n')[:max_lines]
        return '\n'.join(lines)
    
    def extract_defendant_section(self, text: str) -> Optional[str]:
        """
        Extract the section containing defendant information.
        
        Args:
            text: Full document text
            
        Returns:
            Defendant section text or None
        """
        # Find vs position
        vs_match = self.vs_regex.search(text)
        if not vs_match:
            return None
        
        vs_pos = vs_match.start()
        
        # Get text after vs (defendant section)
        start = vs_pos
        # Look for end markers
        end_markers = [
            r'\n\s*COMPLAINT',
            r'\n\s*PETITION',
            r'\n\s*SUMMONS',
            r'\n\s*YOU\s+ARE',
            r'\n\s*TO\s+THE\s+ABOVE',
        ]
        
        end_pos = len(text)
        for marker in end_markers:
            match = re.search(marker, text[vs_pos:], re.IGNORECASE)
            if match:
                end_pos = min(end_pos, vs_pos + match.start())
        
        # Also limit to reasonable length
        end_pos = min(end_pos, vs_pos + 500)
        
        return text[start:end_pos]


def detect_document_type(text: str) -> str:
    """
    Detect the type of legal document.
    
    Args:
        text: Document text
        
    Returns:
        Document type: 'complaint', 'summons', 'petition', 'e_filing', 
                      'statement_of_claim', 'warrant_in_debt', 'unknown'
    """
    text_upper = text.upper()
    
    # Check document type patterns
    type_patterns = [
        (r'\bCOMPLAINT\b', 'complaint'),
        (r'\bSUMMONS\b', 'summons'),
        (r'\bPETITION\b', 'petition'),
        (r'\bSTATEMENT\s+OF\s+CLAIM\b', 'statement_of_claim'),
        (r'\bWARRANT\s+IN\s+DEBT\b', 'warrant_in_debt'),
        (r'\bSMALL\s+CLAIMS\s+AFFIDAVIT\b', 'small_claims_affidavit'),
        (r'(?:E-?FILED|ELECTRONICALLY\s+FILED).*CONFIRMATION', 'e_filing'),
        (r'Filing\s+#\s*\d+.*(?:Accepted|Processing\s+Completed)', 'e_filing'),
        (r'\bNOTICE\s+OF\s+APPEAL\b', 'appeal'),
        (r'\bDEFAULT\s+(?:FINAL\s+)?JUDGMENT\b', 'default_judgment'),
        (r'\bVERIFICATION\b', 'verification'),
    ]
    
    for pattern, doc_type in type_patterns:
        if re.search(pattern, text_upper):
            return doc_type
    
    return 'unknown'


def get_first_page(text: str, approx_chars: int = 3000) -> str:
    """
    Get approximately the first page of text.
    
    Args:
        text: Full document text
        approx_chars: Approximate characters on first page
        
    Returns:
        First page text
    """
    return text[:approx_chars]


def get_zone_score_multiplier(zone: str) -> float:
    """
    Get score multiplier based on zone.
    
    Extractions from appropriate zones get bonus scores.
    
    Args:
        zone: Zone name
        
    Returns:
        Score multiplier (1.0 = no change)
    """
    multipliers = {
        'header': 1.3,    # Case numbers, court info in header
        'parties': 1.2,   # Names in parties section
        'stamp': 1.5,     # Filing dates in stamps
        'body': 1.0,      # Amounts in body
        'unknown': 0.8,   # Unknown zone = penalty
    }
    return multipliers.get(zone, 1.0)

