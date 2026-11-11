Status: Prototype

# Legal PDF Extractor

A prototype Python pipeline that extracts structured fields from legal and court PDF documents (and raw text), with per-field confidence scoring and cross-validation.

## Project Management View

- **Business problem:** Reading court filings by hand to capture case details is slow and error-prone, and a black-box model is hard to audit.
- **User:** An operations or legal-ops analyst who reviews extracted records.
- **Scope:** In: text, PDF and image (OCR) input; seven fields; confidence scores; cross-field checks; batch output to Excel. Out: a user interface, document storage, case-system integration.
- **Key requirements and decisions:** Rules and patterns rather than a trained model, so each field can be traced. Low-confidence fields go to a human review list. PDF libraries load only when needed.
- **Acceptance criteria:** Expected outputs for sample documents in `tests/fixtures/`, with minimum match thresholds in `tests/integration/test_dataset_samples.py`.
- **What is and is not tested:** pytest unit tests for each extractor and validation module, plus integration tests on sample texts. Not tested: real scanned PDFs, OCR quality, unseen layouts.
- **Known limitations:** Samples are template-based, so results do not show real-world accuracy. Patterns are tuned to US court formats.
- **What production would need:** Validation on a labelled set of real filings, a review interface, and monitoring of extraction quality over time.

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
Prototype extraction pipeline with a pytest suite. Built as a portfolio demonstration of document extraction and validation design.
