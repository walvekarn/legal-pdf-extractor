"""
Jurisdiction-specific case number patterns for all 50 US states + DC.

Each state has patterns ordered by specificity (most specific first).
Patterns use raw strings (r'...') for regex.
"""

# Jurisdiction-specific case number patterns
JURISDICTION_CASE_PATTERNS = {
    'California': [
        # Long format: 37-2025-00045678-CU-BC-CTL
        r'\d{2}-\d{4}-\d{8}-[A-Z]{2}-[A-Z]{2}-[A-Z]{3}',
        # Medium format: 30-2025-01234567-CU-CL-CJC
        r'\d{2}-\d{4}-\d{8}-[A-Z]{2}-[A-Z]{2}-[A-Z]{3}',
        # County prefix: RIC2512345, CIVSB2510304
        r'RIC\d{6,8}',
        r'CIVSB\d{6,8}',
        # Standard: 25STCV18234, 25CECG01234
        r'\d{2}[A-Z]{4}\d{5,6}',
        r'\d{2}[A-Z]{2,3}\d{5,6}',
        # San Diego: 37-2025-00067890-CU-BC-CTL
        r'\d{2}-\d{4}-\d{8}-[A-Z]{2}-[A-Z]{2}-[A-Z]{3}',
        # Kern: BCV-25-012345
        r'[A-Z]{3}-\d{2}-\d{6}',
        # General CV format
        r'[A-Z]{2,3}-\d{2}-\d{5,6}',
        r'CV-?\d{2}-\d{5,6}',
        # Sonoma: SCV-271234
        r'SCV-\d{6}',
        # Solano: FCS056789
        r'FCS\d{6}',
        # San Joaquin: STK-CV-UBC-2025-12345
        r'STK-CV-[A-Z]{3}-\d{4}-\d{5}',
        # General numbered
        r'\d{2}CV\d{5,6}',
        r'S-CV-\d{7}',
    ],
    
    'Florida': [
        # Standard: 25-SC-011052, 25-CC-012345
        r'\d{2}-[A-Z]{2}-\d{6}',
        # Long format: 2025-012345-CC-05
        r'\d{4}-\d{6}-[A-Z]{2}-\d{2}',
        # Broward: CONO-25-071047
        r'CONO-\d{2}-\d{6}',
        # Palm Beach long: 502025CC012345XXXXSB, 502025SC012345XXXXMB
        r'\d{2}\d{4}[A-Z]{2}\d{6}[A-Z]{4}[A-Z]{2}',
        # Circuit with suffix: 16-2025-CC-012345-XXXX-MA
        r'\d{2}-\d{4}-[A-Z]{2}-\d{6}-[A-Z]{4}-[A-Z]{2}',
        # General long: 2025-012345-CA-01
        r'\d{4}-\d{6}-[A-Z]{2}-\d{2}',
        # County format: 05-2025-CC-012345-XXXX-XX
        r'\d{2}-\d{4}-[A-Z]{2}-\d{6}-[A-Z]{4}-[A-Z]{2}',
        # Polk: 53-2025-SC-012345-0000-XX
        r'\d{2}-\d{4}-[A-Z]{2}-\d{6}-\d{4}-[A-Z]{2}',
        # Appeal: 4D25-1234
        r'\d[A-Z]\d{2}-\d{4}',
        # Simple: 2025SC012345, 2025CA012345
        r'\d{4}[A-Z]{2}\d{6}',
        # St. Johns: 2025-SC-000123
        r'\d{4}-[A-Z]{2}-\d{6}',
    ],
    
    'Texas': [
        # Harris: 2025-45678-CV
        r'\d{4}-\d{5}-CV',
        # Travis: D-1-GN-25-012345
        r'D-\d-[A-Z]{2}-\d{2}-\d{6}',
        # Tarrant: 2025-002345-3
        r'\d{4}-\d{6}-\d',
        # Dallas: CC-25-12345-E
        r'CC-\d{2}-\d{5}-[A-Z]',
        # Collin: 219-12345-2025
        r'\d{3}-\d{5}-\d{4}',
        # El Paso/Nueces: 2025CCV012345
        r'\d{4}CCV\d{6}',
        # Bexar: 2025-CI-12345
        r'\d{4}-CI-\d{5}',
        # Fort Bend: 2025-DCV-012345
        r'\d{4}-DCV-\d{6}',
        # Cause No format
        r'CAUSE\s*NO\.?\s*:?\s*(\d{4}-\d{5,6}-CV)',
        # General
        r'\d{4}-\d{5,6}-[A-Z]{2}',
    ],
    
    'New York': [
        # Civil Court: CV-087234-25/KI
        r'CV-\d{6}-\d{2}/[A-Z]{2}',
        # Index: 612345/2025
        r'\d{6}/\d{4}',
        # Supreme: 70123/2025
        r'\d{5}/\d{4}',
        # Suffolk: SC-012345-25
        r'SC-\d{6}-\d{2}',
        # Bronx: CV-098765-25/BX
        r'CV-\d{6}-\d{2}/[A-Z]{2}',
    ],
    
    'Arizona': [
        # Justice Court: CC2025-045123
        r'CC\d{4}-\d{6}',
        # Superior: S0300CV202512345
        r'S\d{4}CV\d{9}',
        # Pima: C2025-12345
        r'C\d{4}-\d{5}',
        # Maricopa: CC2025-056789
        r'CC\d{4}-\d{6}',
    ],
    
    'Iowa': [
        # eFile format: LACE139900, LACI012839
        r'LAC[EI]\d{6,}',
        # District: LACE######
        r'LACE\d{6}',
        r'LACI\d{6}',
    ],
    
    'Michigan': [
        # District: 25PO78026C
        r'\d{2}PO\d{5}[A-Z]',
        # Circuit: 25-012345-CK
        r'\d{2}-\d{6}-[A-Z]{2}',
        # Wayne: 25-012345-CK
        r'\d{2}-\d{6}-[A-Z]{2}',
    ],
    
    'New Jersey': [
        # Special Civil Part: MER-DC-005168-23
        r'[A-Z]{3}-DC-\d{6}-\d{2}',
        # Law Division: ESX-L-012345-25
        r'[A-Z]{3}-L-\d{6}-\d{2}',
        # Bergen: BER-SC-012345-25
        r'[A-Z]{3}-SC-\d{6}-\d{2}',
        # General format
        r'[A-Z]{3}-[A-Z]{1,2}-\d{6}-\d{2}',
    ],
    
    'Pennsylvania': [
        # Philadelphia: 2510-12345
        r'\d{4}-\d{5}',
        # Allegheny: GD-25-012345
        r'GD-\d{2}-\d{6}',
        # General
        r'[A-Z]{2}-\d{2}-\d{6}',
    ],
    
    'Ohio': [
        # Common Pleas: CV-25-987654
        r'CV-\d{2}-\d{6}',
        # Municipal: 2025 CVG 012345
        r'\d{4}\s*CVG\s*\d{6}',
        # Franklin: 2025 CVG 012345
        r'\d{4}\s*CV[A-Z]?\s*\d{6}',
    ],
    
    'Illinois': [
        # Cook: 2025M1234567
        r'\d{4}M\d{7}',
        # Lake: 25SC12345
        r'\d{2}SC\d{5}',
        # General
        r'\d{2}[A-Z]{1,2}\d{5,7}',
    ],
    
    'Georgia': [
        # Magistrate: 25MG12345
        r'\d{2}MG\d{5}',
        # Superior: 25-A-12345-S1
        r'\d{2}-[A-Z]-\d{5}-[A-Z]\d',
        # DeKalb: 25M12345
        r'\d{2}M\d{5}',
    ],
    
    'Nevada': [
        # District: A-25-123456-C
        r'A-\d{2}-\d{6}-[A-Z]',
        # Justice: JC25-SC-012345
        r'JC\d{2}-SC-\d{6}',
    ],
    
    'Washington': [
        # King: 25-2-18234-9 SEA
        r'\d{2}-\d-\d{5}-\d\s*[A-Z]{3}',
        # General
        r'\d{2}-\d-\d{5}-\d',
    ],
    
    'Colorado': [
        # Denver: 2025CV031234
        r'\d{4}CV\d{6}',
        # County: 2025C30012345
        r'\d{4}C\d{8}',
    ],
    
    'Maryland': [
        # Baltimore: 24-C-25-012345
        r'\d{2}-C-\d{2}-\d{6}',
        # Prince George's: CAL25-12345
        r'CAL\d{2}-\d{5}',
    ],
    
    'Alaska': [
        # Anchorage: 3AN-25-09931CI
        r'\dAN-\d{2}-\d{5}CI',
        r'\d[A-Z]{2}-\d{2}-\d{5}[A-Z]{2}',
    ],
    
    'Connecticut': [
        # Hartford: HHD-CV25-6078234-S
        r'[A-Z]{3}-CV\d{2}-\d{7}-[A-Z]',
    ],
    
    'Indiana': [
        # Marion: 49D16-2510-SC-012345
        r'\d{2}D\d{2}-\d{4}-SC-\d{6}',
        r'\d{2}D\d{2}-\d{4}-[A-Z]{2}-\d{6}',
    ],
    
    'Virginia': [
        # General District: GV25-012345
        r'GV\d{2}-?\d{6}(?:-\d{2})?',
        # Virginia Beach: GV25012345
        r'GV\d{8}(?:-\d{2})?',
    ],
    
    'Massachusetts': [
        # District: 2578CV000234
        r'\d{4}CV\d{6}',
        # Superior: 2584CV01234
        r'\d{4}CV\d{5}',
    ],
    
    'Tennessee': [
        # General Sessions: 2025GS-12345
        r'\d{4}GS-?\d{5}',
        # Shelby: 2025GC12345
        r'\d{4}GC\d{5}',
    ],
    
    'Missouri': [
        # Jackson: 2516-CV12345
        r'\d{4}-CV\d{5}',
        # St. Louis: 25SL-CC12345
        r'\d{2}SL-CC\d{5}',
    ],
    
    'Minnesota': [
        # Hennepin: 27-CV-25-12345
        r'\d{2}-CV-\d{2}-\d{5}',
        # Ramsey: 62-CV-25-12345
        r'\d{2}-CV-\d{2}-\d{5}',
    ],
    
    'Louisiana': [
        # Orleans: 2025-12345
        r'\d{4}-\d{5}',
    ],
    
    'West Virginia': [
        # Kanawha: 25-C-1234
        r'\d{2}-C-\d{4}',
    ],
    
    'South Carolina': [
        # Richland: 2025-SC-46-12345
        r'\d{4}-SC-\d{2}-\d{5}',
    ],
    
    'Oklahoma': [
        # Oklahoma County: CJ-2025-12345
        r'CJ-\d{4}-\d{5}',
        # Tulsa: CS-2025-67890
        r'CS-\d{4}-\d{5}',
    ],
    
    'Hawaii': [
        # First Circuit: 1CCV-25-0012345
        r'\dCCV-\d{2}-\d{7}',
    ],
    
    'Idaho': [
        # Bingham: CV-2025-1234
        r'CV-\d{4}-\d{4}',
        # Ada: CV01-25-12345
        r'CV\d{2}-\d{2}-\d{5}',
    ],
    
    'Arkansas': [
        # Pulaski: 60DC-25-12345
        r'\d{2}DC-\d{2}-\d{5}',
    ],
    
    'Kentucky': [
        # Jefferson: 25-CI-012345
        r'\d{2}-CI-\d{6}',
    ],
    
    'Rhode Island': [
        # Providence: PC-2025-12345
        r'PC-\d{4}-\d{5}',
    ],
    
    'Maine': [
        # Cumberland: POR-CV-2025-12345
        r'[A-Z]{3}-CV-\d{4}-\d{5}',
    ],
    
    'Wyoming': [
        # Albany: 2025-CV-0012345
        r'\d{4}-CV-\d{7}',
    ],
    
    'Vermont': [
        # Chittenden: 25-CV-12345
        r'\d{2}-CV-\d{5}',
    ],
    
    'Mississippi': [
        # Hinds: 251-2025-CV-12345
        r'\d{3}-\d{4}-CV-\d{5}',
    ],
    
    'Montana': [
        # Lewis and Clark: DDV-2025-123
        r'DDV-\d{4}-\d{3}',
    ],
    
    'Nebraska': [
        # Douglas: 25 CI 12345
        r'\d{2}\s*CI\s*\d{5}',
    ],
    
    'New Hampshire': [
        # Hillsborough: 226-2025-CV-01234
        r'\d{3}-\d{4}-CV-\d{5}',
    ],
    
    'New Mexico': [
        # Bernalillo: D-202-CV-2025-12345
        r'D-\d{3}-CV-\d{4}-\d{5}',
    ],
    
    'North Dakota': [
        # Cass: 09-2025-CV-12345
        r'\d{2}-\d{4}-CV-\d{5}',
    ],
    
    'South Dakota': [
        # Minnehaha: 25-1234
        r'\d{2}-\d{4}',
    ],
    
    'Utah': [
        # Salt Lake: 250912345
        r'\d{9}',
    ],
    
    'Delaware': [
        # New Castle: N25C-10-123 CLS
        r'N\d{2}C-\d{2}-\d{3}\s*[A-Z]{3}',
    ],
    
    'Kansas': [
        # Sedgwick: 2025-CV-012345
        r'\d{4}-CV-\d{6}',
    ],
    
    'Oregon': [
        # Multnomah: 25CV12345
        r'\d{2}CV\d{5}',
    ],
    
    'Wisconsin': [
        # Milwaukee: 2025CV012345
        r'\d{4}CV\d{6}',
    ],
    
    'Alabama': [
        # Jefferson: CV-2025-012345
        r'CV-\d{4}-\d{6}',
        # Statewide / e-file variants: 13-DV-2025-900130.00 (allow optional .## suffix)
        r'\d{2}-[A-Z]{1,4}-\d{4}-\d{6}(?:\.\d{2})?',
    ],
    
    'North Carolina': [
        # Mecklenburg: 25 CVD 12345
        r'\d{2}\s*CVD\s*\d{5}',
    ],
    
    'District of Columbia': [
        # DC Superior: 2025 CA 012345 B
        r'\d{4}\s*CA\s*\d{6}\s*[A-Z]',
    ],
}

# Generic patterns that work across jurisdictions (lower priority)
GENERIC_CASE_PATTERNS = [
    # Standard CV formats
    r'CV[-\s]?\d{2}[-\s]?\d{5,6}',
    r'\d{4}[-\s]?CV[-\s]?\d{5,6}',
    
    # Case No explicit label
    r'(?:CASE|CIVIL\s+ACTION)\s*(?:NO\.?|NUMBER|#)\s*:?\s*([A-Z0-9][-A-Z0-9\s/]{4,30})',
    
    # Docket No
    r'DOCKET\s*(?:NO\.?|NUMBER|#)\s*:?\s*([A-Z0-9][-A-Z0-9\s/]{4,30})',
    
    # File No
    r'FILE\s*(?:NO\.?|NUMBER|#)\s*:?\s*([A-Z0-9][-A-Z0-9\s/]{4,30})',
    
    # Index No
    r'INDEX\s*(?:NO\.?|NUMBER|#)\s*:?\s*([A-Z0-9][-A-Z0-9\s/]{4,30})',
    
    # Cause No
    r'CAUSE\s*(?:NO\.?|NUMBER|#)\s*:?\s*([A-Z0-9][-A-Z0-9\s/]{4,30})',
    
    # Year-based formats
    r'\d{4}[-\s]?[A-Z]{2,4}[-\s]?\d{4,8}',
    r'\d{2}[-\s]?[A-Z]{2,4}[-\s]?\d{4,8}',
    
    # Alphanumeric with separators
    r'[A-Z]{2,5}[-\s]?\d{2,4}[-\s]?\d{4,8}',
]


def get_patterns_for_state(state: str) -> list[str]:
    """Get case number patterns for a specific state."""
    return JURISDICTION_CASE_PATTERNS.get(state, [])


def get_all_patterns() -> list[tuple[str, str | None]]:
    """
    Get all patterns with their associated state.
    Returns list of (pattern, state) tuples.
    Generic patterns have state=None.
    """
    patterns = []
    
    # Add jurisdiction-specific patterns first (higher priority)
    for state, state_patterns in JURISDICTION_CASE_PATTERNS.items():
        for pattern in state_patterns:
            patterns.append((pattern, state))
    
    # Add generic patterns last (lower priority)
    for pattern in GENERIC_CASE_PATTERNS:
        patterns.append((pattern, None))
    
    return patterns

