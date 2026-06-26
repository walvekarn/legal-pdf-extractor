# Legal PDF Extractor

A modular Python pipeline that extracts structured fields from legal and court PDF documents (and raw text), with confidence scoring and cross-validation.

## What it extracts
Court name, county, state, case number, filing date, monetary amount, and party names from legal filings, returning structured, validated output.

## Architecture
```
legal_extractor_v5/
├── main.py            # high-level extract_from_pdf / extract_from_text / process_directory
├── extractors/        # field extractors: court, county, state, case_number, filing_date, amount, name
├── preprocessing/     # normalizer, zone_detector (locates header/caption zones)
├── validation/        # confidence scoring + cross_validator (consistency checks across fields)
├── config/            # patterns, court_types, state_maps, negative_patterns
└── tests/             # unit, integration, and fixtures
```

## How it works
1. **Preprocess** - normalize the text and detect document zones (caption, body).
2. **Extract** - run per-field extractors with regex/rule patterns from `config/`.
3. **Validate** - score confidence per field and cross-check fields for internal consistency (e.g. county matches state).
4. **Output** - return structured records with confidence flags for human review.

## Quick start
```bash
pip install -r requirements.txt
python main.py            # see __main__ for directory/file usage
pytest                    # run the test suite
```

## Design notes
- Rule- and pattern-based by design (deterministic, auditable) rather than a black-box model, so every extracted field is explainable and reviewable.
- Deferred PDF dependency loading to avoid import-time segfaults across environments.
- Test fixtures use generic, public-format legal-document templates.

## Status
Working extraction pipeline with a passing test suite. Built as a portfolio demonstration of document-AI and validation engineering.
