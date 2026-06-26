"""
Expected outputs for test samples.
"""

# Map of sample ID to expected extractions
EXPECTED_EXTRACTIONS = {
    "TRAIN_001": {
        "case_number": "25STCV18234",
        "filing_date": "10/15/2025",
        "state": "California",
        "county": "Los Angeles",
        "court": "Superior",
        "defendant_name": "Michael Anthony Rodriguez",
        "amount": 12847.63
    },
    "TRAIN_002": {
        "case_number": "25-SC-011052",
        "filing_date": "10/13/2025",
        "state": "Florida",
        "county": "Lee",
        "court": "Circuit",
        "defendant_name": "Gloria Vasquez",
        "amount": 4523.89
    },
    "TRAIN_003": {
        "case_number": "2025-45678-CV",
        "filing_date": "10/20/2025",
        "state": "Texas",
        "county": "Harris",
        "court": "District",
        "defendant_name": "Roberto Carlos Mendoza",
        "amount": 8234.56
    },
    "VAL_001": {
        "case_number": "GV25012345",
        "filing_date": "10/25/2025",
        "state": "Virginia",
        "county": "Virginia Beach",
        "court": "General District",
        "defendant_name": "Patricia Ann Johnson",
        "amount": 3456.78
    },
    "VAL_002": {
        "case_number": "25PO78026C",
        "filing_date": "10/18/2025",
        "state": "Michigan",
        "county": "Dearborn",
        "court": "District",
        "defendant_name": "Fatima Zahra Ahmed",
        "amount": 5678.90
    },
    "TEST_001": {
        "case_number": "LACE139900",
        "filing_date": "10/22/2025",
        "state": "Iowa",
        "county": "Linn",
        "court": "District",
        "defendant_name": "James Robert Thompson III",
        "amount": 9876.54
    },
}

# Fields to test for each sample
REQUIRED_FIELDS = ['case_number', 'filing_date', 'state', 'defendant_name', 'amount']
OPTIONAL_FIELDS = ['county', 'court']

