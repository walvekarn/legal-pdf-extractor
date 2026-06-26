"""
Text normalization utilities for legal document processing.

Handles:
- Whitespace normalization
- OCR artifact removal
- Character standardization
- Case normalization
"""

import re
from typing import Optional


def normalize_whitespace(text: str) -> str:
    """
    Collapse multiple whitespace characters to single spaces.
    Preserves newlines for structure detection.
    
    Args:
        text: Input text
        
    Returns:
        Text with normalized whitespace
    """
    # Replace multiple spaces/tabs with single space
    text = re.sub(r'[ \t]+', ' ', text)
    # Replace multiple newlines with double newline (paragraph break)
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Strip leading/trailing whitespace from each line
    lines = [line.strip() for line in text.split('\n')]
    return '\n'.join(lines)


def clean_ocr_artifacts(text: str) -> str:
    """
    Remove common OCR artifacts and errors.
    
    Args:
        text: OCR'd text with potential artifacts
        
    Returns:
        Cleaned text
    """
    # Common OCR substitutions
    ocr_fixes = {
        # Letter O vs number 0
        r'\bN[O0]\.\s*:': 'NO.:',
        r'\bN[O0]\.': 'NO.',
        r'CASE\s*N[O0]\.?': 'CASE NO.',
        
        # Letter l vs number 1
        r'\bl(\d)': r'1\1',  # l followed by digit -> 1
        
        # Common misreads
        r'\bFll\.ED\b': 'FILED',
        r'\bFlLED\b': 'FILED',
        r'\bFILEO\b': 'FILED',
        r'\bCOUNlY\b': 'COUNTY',
        r'\bCOURT\s*,': 'COURT',
        
        # Special characters that OCR might miss
        r'§': 'Section',
        
        # Fix common date OCR issues
        r'(\d{1,2})/(\d{1,2})/(\d{2})(?!\d)': r'\1/\2/20\3',  # 10/15/25 -> 10/15/2025
    }
    
    for pattern, replacement in ocr_fixes.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    
    # Remove isolated single characters that are likely noise (but preserve $)
    text = re.sub(r'\s[^aAiI\d$]\s', ' ', text)
    
    # Remove sequences of random characters (OCR noise)
    text = re.sub(r'[^\w\s.,;:$()-]{3,}', '', text)
    
    return text


def normalize_legal_text(text: str) -> str:
    """
    Apply legal document-specific normalizations.
    
    Args:
        text: Legal document text
        
    Returns:
        Normalized text
    """
    # Standardize common legal abbreviations
    legal_normalizations = {
        r'\bv\.?\s': 'vs. ',
        r'\bVS\.?\s': 'vs. ',
        r'\bVERSUS\s': 'vs. ',
        r'-against-': 'vs.',
        r'\bNo\.\s*:?\s*': 'NO. ',
        r'\bNO\s*:?\s*': 'NO. ',
        r'\bDkt\.?\s*:?\s*': 'DOCKET ',
        r'\bDocket\s*:?\s*': 'DOCKET ',
    }
    
    for pattern, replacement in legal_normalizations.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    
    return text


def normalize_currency(text: str) -> str:
    """
    Standardize currency formats.
    
    Args:
        text: Text with currency values
        
    Returns:
        Text with standardized currency format
    """
    # Remove spaces between $ and amount
    text = re.sub(r'\$\s+(\d)', r'$\1', text)
    
    # Standardize currency with commas
    # $1234.56 -> $1,234.56 (add missing commas)
    def add_commas(match):
        amount = match.group(1)
        parts = amount.split('.')
        integer_part = parts[0]
        # Add commas
        integer_with_commas = '{:,}'.format(int(integer_part.replace(',', '')))
        if len(parts) > 1:
            return f'${integer_with_commas}.{parts[1]}'
        return f'${integer_with_commas}'
    
    text = re.sub(r'\$([0-9,]+\.?\d*)', add_commas, text)
    
    return text


def normalize_dates(text: str) -> str:
    """
    Standardize date formats for easier extraction.
    
    Args:
        text: Text with various date formats
        
    Returns:
        Text with standardized dates
    """
    # Month name mappings
    months = {
        'january': '01', 'jan': '01',
        'february': '02', 'feb': '02',
        'march': '03', 'mar': '03',
        'april': '04', 'apr': '04',
        'may': '05',
        'june': '06', 'jun': '06',
        'july': '07', 'jul': '07',
        'august': '08', 'aug': '08',
        'september': '09', 'sep': '09', 'sept': '09',
        'october': '10', 'oct': '10',
        'november': '11', 'nov': '11',
        'december': '12', 'dec': '12',
    }
    
    # Convert "Month DD, YYYY" to "MM/DD/YYYY"
    def convert_month_name(match):
        month_name = match.group(1).lower()
        day = match.group(2)
        year = match.group(3)
        
        month_num = months.get(month_name)
        if month_num:
            return f'{month_num}/{day.zfill(2)}/{year}'
        return match.group(0)
    
    # Match various month name formats
    text = re.sub(
        r'\b(January|February|March|April|May|June|July|August|September|October|November|December|'
        r'Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s*(\d{4})\b',
        convert_month_name,
        text,
        flags=re.IGNORECASE
    )
    
    # Remove ordinal suffixes from dates: 15th -> 15
    text = re.sub(r'(\d{1,2})(st|nd|rd|th)\b', r'\1', text)
    
    return text


def normalize_text(text: str, 
                   clean_ocr: bool = True,
                   normalize_legal: bool = True,
                   normalize_money: bool = True,
                   normalize_date: bool = True) -> str:
    """
    Apply all text normalizations.
    
    Args:
        text: Input text
        clean_ocr: Whether to clean OCR artifacts
        normalize_legal: Whether to apply legal text normalizations
        normalize_money: Whether to normalize currency formats
        normalize_date: Whether to normalize date formats
        
    Returns:
        Fully normalized text
    """
    if not text:
        return ""
    
    # Always normalize whitespace
    text = normalize_whitespace(text)
    
    if clean_ocr:
        text = clean_ocr_artifacts(text)
    
    if normalize_legal:
        text = normalize_legal_text(text)
    
    if normalize_money:
        text = normalize_currency(text)
    
    if normalize_date:
        text = normalize_dates(text)
    
    return text


def extract_text_blocks(text: str) -> list[str]:
    """
    Split text into logical blocks based on paragraph breaks.
    
    Args:
        text: Normalized text
        
    Returns:
        List of text blocks
    """
    # Split on double newlines (paragraph breaks)
    blocks = re.split(r'\n\n+', text)
    # Filter empty blocks
    return [block.strip() for block in blocks if block.strip()]


def find_position(text: str, pattern: str, case_sensitive: bool = False) -> Optional[int]:
    """
    Find the position of a pattern in text.
    
    Args:
        text: Text to search
        pattern: Pattern to find
        case_sensitive: Whether search is case-sensitive
        
    Returns:
        Position of first match or None
    """
    if not case_sensitive:
        text_search = text.upper()
        pattern_search = pattern.upper()
    else:
        text_search = text
        pattern_search = pattern
    
    pos = text_search.find(pattern_search)
    return pos if pos >= 0 else None


def get_context_window(text: str, position: int, 
                       before: int = 100, after: int = 100) -> str:
    """
    Get a context window around a position in text.
    
    Args:
        text: Full text
        position: Center position
        before: Characters before position
        after: Characters after position
        
    Returns:
        Context string
    """
    start = max(0, position - before)
    end = min(len(text), position + after)
    return text[start:end]

