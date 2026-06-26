"""
Test fixtures - sample document texts for testing.

These samples represent common document formats across jurisdictions.
"""

# Training samples from dataset
TRAIN_SAMPLES = [
    {
        "id": "TRAIN_001",
        "input": """ELECTRONICALLY FILED
Superior Court of California
County of Los Angeles
10/15/2025 02:34:18 PM
Sherri R. Carter, Executive Officer/Clerk of Court
By: Deputy Clerk

CASE NO.: 25STCV18234

WELLS FARGO BANK, N.A.,
                    Plaintiff,
vs.

MICHAEL ANTHONY RODRIGUEZ,
                    Defendant.

COMPLAINT FOR MONEY DUE ON CREDIT CARD ACCOUNT

Plaintiff WELLS FARGO BANK, N.A., complains and alleges as follows:

1. Defendant MICHAEL ANTHONY RODRIGUEZ is indebted to Plaintiff in the principal sum of $12,847.63, plus interest, attorney's fees, and costs.

2. Despite demand, Defendant has failed to pay said sum or any part thereof.

WHEREFORE, Plaintiff prays for judgment against Defendant in the sum of $12,847.63.
""",
        "output": {
            "case_number": "25STCV18234",
            "filing_date": "10/15/2025",
            "state": "California",
            "county": "Los Angeles",
            "court": "Superior",
            "defendant_name": "Michael Anthony Rodriguez",
            "amount": 12847.63
        }
    },
    {
        "id": "TRAIN_002",
        "input": """IN THE CIRCUIT COURT OF THE TWENTIETH JUDICIAL CIRCUIT
IN AND FOR LEE COUNTY, FLORIDA
CIVIL ACTION

CASE NO.: 25-SC-011052

WELLS FARGO BANK, N.A.,
            Plaintiff(s),
vs.

GLORIA VASQUEZ,
            Defendant(s).

SUMMONS TO APPEAR FOR PRETRIAL CONFERENCE/MEDIATION

GLORIA VASQUEZ
423 SE 31ST TER
CAPE CORAL FL 33904-3473

Filing Date/Time: 10/13/2025 02:17:24 PM

YOU ARE HEREBY NOTIFIED that you are scheduled to appear for a PRETRIAL CONFERENCE.

STATEMENT OF CLAIM: Plaintiff claims damages in the amount of $4,523.89.
""",
        "output": {
            "case_number": "25-SC-011052",
            "filing_date": "10/13/2025",
            "state": "Florida",
            "county": "Lee",
            "court": "Circuit",
            "defendant_name": "Gloria Vasquez",
            "amount": 4523.89
        }
    },
    {
        "id": "TRAIN_003",
        "input": """IN THE DISTRICT COURT OF HARRIS COUNTY, TEXAS
219TH JUDICIAL DISTRICT

CAUSE NO.: 2025-45678-CV

WELLS FARGO BANK, N.A.,
            Plaintiff,
VS.

ROBERTO CARLOS MENDOZA,
            Defendant.

ORIGINAL PETITION

FILED
10/20/2025

Plaintiff respectfully shows the Court:

1. Defendant is indebted to Plaintiff in the principal amount of $8,234.56.

PRAYER

Plaintiff prays for judgment against Defendant for $8,234.56.
""",
        "output": {
            "case_number": "2025-45678-CV",
            "filing_date": "10/20/2025",
            "state": "Texas",
            "county": "Harris",
            "court": "District",
            "defendant_name": "Roberto Carlos Mendoza",
            "amount": 8234.56
        }
    },
]

# Validation samples
VALIDATION_SAMPLES = [
    {
        "id": "VAL_001",
        "input": """COMMONWEALTH OF VIRGINIA
GENERAL DISTRICT COURT
CITY OF VIRGINIA BEACH

Case No.: GV25012345

WELLS FARGO BANK, N.A.
                    Plaintiff
v.

JOHNSON, PATRICIA ANN
                    Defendant

WARRANT IN DEBT

Filing Date: 10/25/2025

PRINCIPAL DUE: $3,456.78
""",
        "output": {
            "case_number": "GV25012345",
            "filing_date": "10/25/2025",
            "state": "Virginia",
            "county": "Virginia Beach",
            "court": "General District",
            "defendant_name": "Patricia Ann Johnson",
            "amount": 3456.78
        }
    },
    {
        "id": "VAL_002",
        "input": """STATE OF MICHIGAN
25TH DISTRICT COURT
DEARBORN DIVISION

Case No.: 25PO78026C

WELLS FARGO BANK, N.A.
                    Plaintiff,
vs.

AHMED, FATIMA ZAHRA
                    Defendant.

FILED: 10/18/2025

STATEMENT OF CLAIM

Plaintiff claims from Defendant the sum of $5,678.90 plus costs.
""",
        "output": {
            "case_number": "25PO78026C",
            "filing_date": "10/18/2025",
            "state": "Michigan",
            "county": "Dearborn",
            "court": "District",
            "defendant_name": "Fatima Zahra Ahmed",
            "amount": 5678.90
        }
    },
]

# Test samples
TEST_SAMPLES = [
    {
        "id": "TEST_001",
        "input": """STATE OF IOWA
DISTRICT COURT OF IOWA
LINN COUNTY

DOCKET NO.: LACE139900

WELLS FARGO BANK, N.A.,
            Plaintiff,
vs.

THOMPSON, JAMES ROBERT III
            Defendant.

E-FILED 10/22/2025 03:45:22 PM

COMPLAINT

Plaintiff claims the principal sum of $9,876.54.
""",
        "output": {
            "case_number": "LACE139900",
            "filing_date": "10/22/2025",
            "state": "Iowa",
            "county": "Linn",
            "court": "District",
            "defendant_name": "James Robert Thompson III",
            "amount": 9876.54
        }
    },
]

# Edge cases for testing
EDGE_CASES = [
    # LAST, FIRST format
    {
        "id": "EDGE_001",
        "description": "LAST, FIRST format name",
        "input": "Plaintiff vs.\nGONZALEZ-MORENO, ANA MARIA\nDefendant",
        "expected_name": "Ana Maria Gonzalez-Moreno"
    },
    # Suffix handling
    {
        "id": "EDGE_002",
        "description": "Name with suffix",
        "input": "Plaintiff vs.\nMURPHY, SEAN MICHAEL IV\nDefendant",
        "expected_name": "Sean Michael Murphy IV"
    },
    # Louisiana parish
    {
        "id": "EDGE_003",
        "description": "Louisiana parish",
        "input": "IN THE DISTRICT COURT\nPARISH OF ORLEANS\nSTATE OF LOUISIANA",
        "expected_county": "Orleans"
    },
    # Multiple amounts (select principal)
    {
        "id": "EDGE_004",
        "description": "Multiple amounts",
        "input": "Defendant owes the principal sum of $8,765.43, plus interest of $500.00",
        "expected_amount": 8765.43
    },
    # Hyphenated county
    {
        "id": "EDGE_005",
        "description": "Hyphenated county",
        "input": "IN AND FOR MIAMI-DADE COUNTY, FLORIDA",
        "expected_county": "Miami-Dade"
    },
]

# All samples combined for iteration
ALL_SAMPLES = TRAIN_SAMPLES + VALIDATION_SAMPLES + TEST_SAMPLES

