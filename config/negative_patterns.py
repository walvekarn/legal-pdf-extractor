"""
Negative patterns - what NOT to extract for each field.

These patterns help reject false positives like phone numbers,
ZIP codes, filing fees, attorney names, etc.
"""

import re

# Patterns that should NOT be matched as case numbers
CASE_NUMBER_NEGATIVE_PATTERNS = [
    # Phone numbers
    r'^\d{3}[-.\s]?\d{3}[-.\s]?\d{4}$',
    r'^\(\d{3}\)\s*\d{3}[-.\s]?\d{4}$',
    r'^1[-.\s]?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}$',
    
    # ZIP codes
    r'^\d{5}$',
    r'^\d{5}[-\s]?\d{4}$',
    
    # Pure dates
    r'^\d{1,2}/\d{1,2}/\d{2,4}$',
    r'^\d{1,2}-\d{1,2}-\d{2,4}$',
    r'^\d{4}-\d{2}-\d{2}$',
    
    # Pure years
    r'^(19|20)\d{2}$',
    
    # Money amounts
    r'^\$[\d,]+\.?\d*$',
    r'^[\d,]+\.\d{2}$',
    
    # Pure numbers (too short or too long)
    r'^\d{1,4}$',  # Too short
    r'^\d{15,}$',  # Too long
    
    # Social Security Number pattern
    r'^\d{3}[-\s]?\d{2}[-\s]?\d{4}$',
    
    # Account numbers (typically 16 digits)
    r'^\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}$',
    
    # Fax numbers
    r'^FAX\s*:?\s*\d',
]

# Words/phrases in case number context that indicate false positive
CASE_NUMBER_NEGATIVE_CONTEXTS = [
    'TOTAL AMOUNT',
    'AMOUNT DUE',
    'PLAINTIFF',
    'DEFENDANT',
    'TRANSACTION',
    'JUDGE',
    'TRIAL DATE',
    'CASE NAME',
    'COURT USE',
    'FOR COURT USE',
    'ACCOUNT',
    'CREDIT CARD',
    'PHONE',
    'FAX',
    'ADDRESS',
]

# Amount patterns that should NOT be extracted (fees, not principal)
AMOUNT_NEGATIVE_CONTEXTS = [
    r'filing\s+fee',
    r'service\s+fee',
    r'service\s+charge',
    r'attorney.?s?\s+fee',
    r'attorney\s+fee',
    # catch attorney fees / attorney's fees / attorneys fees / attorneys' fees
    r"attorney(?:'s|s'|s)?\s+fees?",
    r'legal\s+fee',
    r'court\s+cost',
    r'court\s+fee',
    r'processing\s+fee',
    r'late\s+fee',
    r'late\s+charge',
    r'interest\s+at\s+\d+',
    r'interest\s+rate',
    r'\bAPR\b',
    r'annual\s+percentage',
    r'credit\s+limit',
    r'total\s+judgment',  # Want principal, not total
    r'total\s+due',       # Could include fees
    r'total\s+paid',
    r'total\s+fee',
    r'surcharge',
    r'penalty',
    r'convenience\s+fee',
    # Jurisdiction / form boilerplate caps (not the actual claim)
    r'does\s+not\s+exceed',
    r'not\s+to\s+exceed',
    r'limited\s+civil',
    r'jurisdiction',
    r'amount\s+demanded',
    r'exceeds\s+\$\s*\d',
]

# Date contexts that are NOT filing dates
DATE_NEGATIVE_CONTEXTS = [
    r'service\s+date',
    r'date\s+of\s+service',
    r'served\s+on',
    r'trial\s+date',
    r'hearing\s+date',
    r'conference\s+date',
    r'due\s+date',
    r'payment\s+due',
    r'executed\s+on',
    r'date\s+executed',
    r'agreement\s+date',
    r'contract\s+date',
    r'birth\s+date',
    r'dob\s*:',
    r'expiration\s+date',
    r'exp\s+date',
    r'judgment\s+date',
    r'default\s+date',
    r'last\s+payment',
    r'statement\s+date',
    r'on\s+or\s+about',
    r'complaint\s+alleges.*\d{1,2}/\d{1,2}',  # Date in complaint body
]

# Names that should NOT be extracted as defendant
NAME_NEGATIVE_PATTERNS = [
    # Titles and roles
    r'\bESQ\.?\b',
    r'\bATTORNEY\b',
    r'\bCOUNSEL\b',
    r'\bCLERK\b',
    r'\bJUDGE\b',
    r'\bMAGISTRATE\b',
    r'\bNOTARY\b',
    r'\bWITNESS\b',
    r'\bDEPUTY\b',
    r'\bOFFICER\b',
    r'\bSHERIFF\b',
    r'\bMARSHAL\b',
    
    # Plaintiff/bank names
    r'\bWELLS\s+FARGO\b',
    r'\bN\.?A\.?\s*$',  # Bank suffix
    r'\bBANK\s*,?\s*N\.?A\.?',
    r'\bCREDIT\s+UNION\b',
    r'\bFINANCIAL\b',
    r'\bSERVICES?\s+LLC\b',
    r'\bCOLLECTION\b',
    
    # Corporate suffixes that indicate wrong entity
    r'\bINC\.?\s*$',
    r'\bLLC\s*$',
    r'\bCORP\.?\s*$',
    r'\bCORPORATION\s*$',
    r'\bL\.?P\.?\s*$',
    r'\bLTD\.?\s*$',
    
    # Generic words
    r'^THE\s',
    r'^IN\s+THE\b',
    r'^STATE\s+OF\b',
    r'^COUNTY\s+OF\b',
    r'^COURT\b',
    r'^PLAINTIFF\b',
    r'^DEFENDANT\b',

    # Document titles / non-name boilerplate
    r'\bCOMPLAINT\b',
    r'\bSUMMONS\b',
    r'\bCERTIFICATE\b',
    r'\bWARRANT\b',
    r'\bNOTICE\b',
    r'\bCASE\s+HISTORY\b',
    r'\bCASE\s+INFORMATION\b',
    r'\bPRAYER\s+FOR\s+RELIEF\b',
    r'\bYOU\s+ARE\b',
    r'\bYOU\s+SHALL\b',
    r'\bHEREBY\b',
    r'\bAPPEAR\b',
]

# Words that indicate this is not a defendant name
NAME_BLACKLIST_WORDS = {
    # Roles
    'attorney', 'counsel', 'clerk', 'judge', 'magistrate', 'notary',
    'witness', 'deputy', 'officer', 'sheriff', 'marshal', 'esq',
    
    # Court/legal terms
    'court', 'plaintiff', 'defendant', 'petitioner', 'respondent',
    'appellant', 'appellee', 'state', 'county', 'district', 'circuit',
    'superior', 'justice', 'municipal',
    
    # Financial terms
    'bank', 'credit', 'financial', 'services', 'collection', 'wells', 'fargo',
    
    # Corporate
    'inc', 'llc', 'corp', 'corporation', 'company', 'ltd',
    
    # States (shouldn't be names)
    'california', 'florida', 'texas', 'new york', 'arizona', 'georgia',
}


def is_negative_case_number(candidate: str) -> bool:
    """Check if a case number candidate matches negative patterns."""
    candidate_clean = candidate.strip().upper()
    
    for pattern in CASE_NUMBER_NEGATIVE_PATTERNS:
        if re.match(pattern, candidate_clean, re.IGNORECASE):
            return True
    
    return False


def has_negative_case_context(text: str, position: int, window: int = 50) -> bool:
    """Check if text around position contains negative context words."""
    start = max(0, position - window)
    end = min(len(text), position + window)
    context = text[start:end].upper()
    
    for word in CASE_NUMBER_NEGATIVE_CONTEXTS:
        if word in context:
            return True
    
    return False


def is_negative_amount_context(context: str) -> bool:
    """Check if context indicates this is a fee, not principal amount."""
    context_lower = context.lower()
    
    for pattern in AMOUNT_NEGATIVE_CONTEXTS:
        if re.search(pattern, context_lower):
            return True
    
    return False


def is_negative_date_context(context: str) -> bool:
    """Check if context indicates this is NOT a filing date."""
    context_lower = context.lower()
    
    for pattern in DATE_NEGATIVE_CONTEXTS:
        if re.search(pattern, context_lower):
            return True
    
    return False


def is_negative_name(candidate: str) -> bool:
    """Check if a name candidate matches negative patterns."""
    candidate_upper = candidate.upper()
    
    for pattern in NAME_NEGATIVE_PATTERNS:
        if re.search(pattern, candidate_upper):
            return True
    
    # Check blacklist words
    candidate_lower = candidate.lower()
    for word in NAME_BLACKLIST_WORDS:
        if word in candidate_lower:
            return True
    
    return False


# Compile all patterns for efficiency
COMPILED_CASE_NEGATIVE = [re.compile(p, re.IGNORECASE) for p in CASE_NUMBER_NEGATIVE_PATTERNS]
COMPILED_AMOUNT_NEGATIVE = [re.compile(p, re.IGNORECASE) for p in AMOUNT_NEGATIVE_CONTEXTS]
COMPILED_DATE_NEGATIVE = [re.compile(p, re.IGNORECASE) for p in DATE_NEGATIVE_CONTEXTS]
COMPILED_NAME_NEGATIVE = [re.compile(p, re.IGNORECASE) for p in NAME_NEGATIVE_PATTERNS]


# Combined export for convenience
NEGATIVE_PATTERNS = {
    'case_number': {
        'patterns': CASE_NUMBER_NEGATIVE_PATTERNS,
        'contexts': CASE_NUMBER_NEGATIVE_CONTEXTS,
        'check': is_negative_case_number,
        'check_context': has_negative_case_context,
    },
    'amount': {
        'contexts': AMOUNT_NEGATIVE_CONTEXTS,
        'check_context': is_negative_amount_context,
    },
    'filing_date': {
        'contexts': DATE_NEGATIVE_CONTEXTS,
        'check_context': is_negative_date_context,
    },
    'name': {
        'patterns': NAME_NEGATIVE_PATTERNS,
        'blacklist': NAME_BLACKLIST_WORDS,
        'check': is_negative_name,
    },
}

