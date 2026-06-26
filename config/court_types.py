"""
Court type mappings and variations for all US court types.
"""

# Primary court types with all known variations/aliases
COURT_TYPES = {
    'Superior': {
        'canonical': 'Superior',
        'patterns': [
            r'SUPERIOR\s+COURT',
            r'SUPERIOR\s+CT\b',
        ],
        'states': ['California', 'Arizona', 'Georgia', 'Washington', 'Connecticut', 
                   'New Jersey', 'Delaware', 'New Hampshire', 'Vermont', 'Rhode Island',
                   'Massachusetts', 'Alaska', 'District of Columbia'],
    },
    'District': {
        'canonical': 'District',
        'patterns': [
            r'DISTRICT\s+COURT',
            r'DISTRICT\s+CT\b',
            r'U\.?S\.?\s+DISTRICT',
        ],
        'states': ['Texas', 'Nevada', 'Colorado', 'Iowa', 'Nebraska', 'Kansas',
                   'Minnesota', 'North Dakota', 'South Dakota', 'Idaho', 'Montana',
                   'Wyoming', 'New Mexico', 'Utah', 'Oklahoma', 'Virginia', 'Maine',
                   'Massachusetts', 'Michigan', 'Hawaii'],
    },
    'Circuit': {
        'canonical': 'Circuit',
        'patterns': [
            r'CIRCUIT\s+COURT',
            r'CIRCUIT\s+CT\b',
        ],
        'states': ['Florida', 'Illinois', 'Maryland', 'Missouri', 'Oregon', 
                   'Wisconsin', 'West Virginia', 'Kentucky', 'Alabama', 'Mississippi',
                   'Arkansas', 'Tennessee', 'South Carolina', 'Michigan', 'Hawaii'],
    },
    'County': {
        'canonical': 'County',
        'patterns': [
            r'COUNTY\s+COURT',
            r'COUNTY\s+CT\b',
            r'COUNTY\s+CIVIL',
        ],
        'states': ['Florida', 'Texas', 'New York', 'Colorado', 'Nebraska'],
    },
    'Justice': {
        'canonical': 'Justice',
        'patterns': [
            r'JUSTICE\s+COURT',
            r'JUSTICE\s+CT\b',
            r'JUSTICE\s+OF\s+THE\s+PEACE',
            r'J\.?P\.?\s+COURT',
        ],
        'states': ['Arizona', 'Nevada', 'Texas', 'Utah', 'Montana'],
    },
    'Magistrate': {
        'canonical': 'Magistrate',
        'patterns': [
            r'MAGISTRATE\s+COURT',
            r'MAGISTRATE\'?S?\s+COURT',
            r'MAGISTRATE\s+CT\b',
        ],
        'states': ['Georgia', 'South Carolina', 'West Virginia'],
    },
    'Small Claims': {
        'canonical': 'Small Claims',
        'patterns': [
            r'SMALL\s+CLAIMS\s+COURT',
            r'SMALL\s+CLAIMS',
        ],
        'states': ['California', 'Indiana', 'Michigan'],
    },
    'General Sessions': {
        'canonical': 'General Sessions',
        'patterns': [
            r'GENERAL\s+SESSIONS\s+COURT',
            r'GENERAL\s+SESSIONS',
            r'GEN\.?\s+SESSIONS',
        ],
        'states': ['Tennessee', 'South Carolina'],
    },
    'Common Pleas': {
        'canonical': 'Common Pleas',
        'patterns': [
            r'COURT\s+OF\s+COMMON\s+PLEAS',
            r'COMMON\s+PLEAS',
            r'C\.?P\.?\s+COURT',
        ],
        'states': ['Ohio', 'Pennsylvania'],
    },
    'Civil': {
        'canonical': 'Civil',
        'patterns': [
            r'CIVIL\s+COURT',
            r'CIVIL\s+CT\b',
            r'CIVIL\s+DIVISION',
        ],
        'states': ['New York', 'Florida'],
    },
    'Supreme': {
        'canonical': 'Supreme',
        'patterns': [
            r'SUPREME\s+COURT',
            r'SUPREME\s+CT\b',
        ],
        'states': ['New York'],  # NY Supreme Court is a trial court
    },
    'Municipal': {
        'canonical': 'Municipal',
        'patterns': [
            r'MUNICIPAL\s+COURT',
            r'MUNICIPAL\s+CT\b',
        ],
        'states': ['Ohio', 'California', 'New Mexico', 'Kansas'],
    },
    'Appellate': {
        'canonical': 'Appellate',
        'patterns': [
            r'APPELLATE\s+COURT',
            r'COURT\s+OF\s+APPEAL',
            r'APPEALS?\s+COURT',
        ],
        'states': [],  # All states have appellate courts
    },
    'Trial': {
        'canonical': 'Trial',
        'patterns': [
            r'TRIAL\s+COURT',
        ],
        'states': ['Massachusetts'],
    },
}

# Compile all patterns into a flat list for quick matching
COURT_TYPE_PATTERNS = []
for court_type, info in COURT_TYPES.items():
    for pattern in info['patterns']:
        COURT_TYPE_PATTERNS.append((pattern, court_type))


def get_court_type(text: str) -> str | None:
    """
    Extract court type from text.
    Returns the canonical court type name or None.
    """
    import re
    text_upper = text.upper()
    
    for pattern, court_type in COURT_TYPE_PATTERNS:
        if re.search(pattern, text_upper):
            return COURT_TYPES[court_type]['canonical']
    
    return None


def is_valid_court_for_state(court_type: str, state: str) -> bool:
    """
    Check if a court type is valid for a given state.
    Returns True if valid or if we can't validate (unknown court type).
    """
    if court_type not in COURT_TYPES:
        return True  # Unknown court type, assume valid
    
    valid_states = COURT_TYPES[court_type]['states']
    if not valid_states:  # Empty list means valid for all states
        return True
    
    return state in valid_states


def get_all_court_types() -> list[str]:
    """Return list of all canonical court type names."""
    return [info['canonical'] for info in COURT_TYPES.values()]

