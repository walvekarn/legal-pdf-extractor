"""
Main entry point for Legal PDF Extractor v5.

Provides high-level functions for extracting from PDFs and text,
and processing entire directories.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import re
from pathlib import Path
from typing import Optional, Any
from dataclasses import dataclass, field
from datetime import datetime

# PDF processing imports - deferred to avoid segfaults during import
HAS_PYMUPDF = False
HAS_OCR = False

def _check_pdf_deps():
    """Check for PDF dependencies without crashing on import."""
    global HAS_PYMUPDF
    try:
        import fitz  # PyMuPDF
        HAS_PYMUPDF = True
    except (ImportError, OSError):
        HAS_PYMUPDF = False
    return HAS_PYMUPDF

def _check_ocr_deps():
    """Check for OCR dependencies without crashing on import."""
    global HAS_OCR
    try:
        import pytesseract
        from PIL import Image
        HAS_OCR = True
    except (ImportError, OSError):
        HAS_OCR = False
    return HAS_OCR

# Internal imports
from preprocessing.normalizer import normalize_text
from preprocessing.zone_detector import ZoneDetector, detect_document_type
from extractors.state import StateExtractor
from extractors.county import CountyExtractor
from extractors.court import CourtExtractor
from extractors.case_number import CaseNumberExtractor
from extractors.filing_date import FilingDateExtractor
from extractors.name import NameExtractor
from extractors.amount import AmountExtractor
from validation.cross_validator import CrossValidator
from validation.confidence import ConfidenceScorer, calculate_document_confidence, get_review_queue
from output.excel_writer import ExcelWriter, ExtractionRecord


@dataclass
class DocumentExtractionResult:
    """Complete extraction result for a document."""
    
    source_file: str
    document_type: str = "unknown"
    
    # Extracted values
    case_number: Optional[str] = None
    filing_date: Optional[str] = None
    state: Optional[str] = None
    county: Optional[str] = None
    court: Optional[str] = None
    defendant_name: Optional[str] = None
    amount: Optional[float] = None
    
    # Confidence scores (0-100)
    confidence_scores: dict = field(default_factory=dict)
    overall_confidence: float = 0.0
    
    # Validation
    warnings: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    needs_review: bool = True
    review_fields: list = field(default_factory=list)
    
    # Raw extraction results for debugging
    raw_results: dict = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'source_file': self.source_file,
            'document_type': self.document_type,
            'case_number': self.case_number,
            'filing_date': self.filing_date,
            'state': self.state,
            'county': self.county,
            'court': self.court,
            'defendant_name': self.defendant_name,
            'amount': self.amount,
            'overall_confidence': self.overall_confidence,
            'confidence_scores': {k: v.adjusted_score if hasattr(v, 'adjusted_score') else v 
                                  for k, v in self.confidence_scores.items()},
            'warnings': self.warnings,
            'errors': self.errors,
            'needs_review': self.needs_review,
            'review_fields': self.review_fields,
        }


class LegalDocumentExtractor:
    """
    Main extractor class that coordinates all extraction strategies.
    """
    
    def __init__(self):
        """Initialize all extractors."""
        self.zone_detector = ZoneDetector()
        self.state_extractor = StateExtractor()
        self.county_extractor = CountyExtractor()
        self.court_extractor = CourtExtractor()
        self.case_number_extractor = CaseNumberExtractor()
        self.filing_date_extractor = FilingDateExtractor()
        self.name_extractor = NameExtractor()
        self.amount_extractor = AmountExtractor()
        
        self.validator = CrossValidator()
        self.confidence_scorer = ConfidenceScorer()
    
    def extract_from_text(self, text: str, source_file: str = "unknown") -> DocumentExtractionResult:
        """
        Extract all fields from text.
        
        Args:
            text: Document text
            source_file: Source file path for reference
            
        Returns:
            DocumentExtractionResult with all extractions
        """
        result = DocumentExtractionResult(source_file=source_file)
        
        # Normalize text
        normalized_text = normalize_text(text)
        
        # Detect document type
        result.document_type = detect_document_type(normalized_text)
        
        # Detect zones
        zones = self.zone_detector.detect_zones(normalized_text)
        
        # Extract state first (needed for other extractions)
        state_result = self.state_extractor.extract(normalized_text, zones)
        result.state = state_result.value
        result.raw_results['state'] = state_result
        
        # Build context with state
        context = {'state': result.state}
        
        # Extract remaining fields
        county_result = self.county_extractor.extract(normalized_text, zones, context)
        result.county = county_result.value
        result.raw_results['county'] = county_result
        
        court_result = self.court_extractor.extract(normalized_text, zones, context)
        result.court = court_result.value
        result.raw_results['court'] = court_result
        
        case_result = self.case_number_extractor.extract(normalized_text, zones, context)
        result.case_number = case_result.value
        result.raw_results['case_number'] = case_result
        
        date_result = self.filing_date_extractor.extract(normalized_text, zones, context)
        result.filing_date = date_result.value
        result.raw_results['filing_date'] = date_result
        
        name_result = self.name_extractor.extract(normalized_text, zones, context)
        result.defendant_name = name_result.value
        result.raw_results['defendant_name'] = name_result
        
        amount_result = self.amount_extractor.extract(normalized_text, zones, context)
        result.amount = amount_result.value
        result.raw_results['amount'] = amount_result
        
        # Cross-validate
        extractions = {
            'state': result.state,
            'county': result.county,
            'court': result.court,
            'case_number': result.case_number,
            'filing_date': result.filing_date,
            'defendant_name': result.defendant_name,
            'amount': result.amount,
        }
        
        validation_result = self.validator.validate(extractions)
        result.warnings = validation_result.warnings
        result.errors = validation_result.errors
        
        # Calculate confidence scores
        result.confidence_scores = self.confidence_scorer.score_all(
            result.raw_results,
            validation_result.confidence_adjustments
        )
        
        result.overall_confidence = calculate_document_confidence(result.confidence_scores)
        result.review_fields = get_review_queue(result.confidence_scores)
        result.needs_review = len(result.review_fields) > 0
        
        return result
    
    def extract_from_pdf(self, pdf_path: str) -> DocumentExtractionResult:
        """
        Extract all fields from a PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            DocumentExtractionResult with all extractions
        """
        if not _check_pdf_deps():
            raise ImportError("PDF extraction requires PyMuPDF. Install with: pip install PyMuPDF")
        
        text = self._extract_pdf_text(pdf_path)
        return self.extract_from_text(text, source_file=pdf_path)
    
    def extract_from_image(self, image_path: str) -> DocumentExtractionResult:
        """
        Extract all fields from an image using OCR.
        
        Args:
            image_path: Path to image file
            
        Returns:
            DocumentExtractionResult with all extractions
        """
        if not _check_ocr_deps():
            raise ImportError("Image extraction requires pytesseract and Pillow. Install with: pip install pytesseract Pillow")
        
        text = self._ocr_image(image_path)
        return self.extract_from_text(text, source_file=image_path)
    
    def _extract_pdf_text(self, pdf_path: str) -> str:
        """Extract text from PDF using PyMuPDF."""
        import fitz  # PyMuPDF
        
        text_parts = []
        
        with fitz.open(pdf_path) as doc:
            for page_num, page in enumerate(doc):
                text = page.get_text()
                
                # If text extraction fails, try OCR
                if not text.strip() and _check_ocr_deps():
                    import pytesseract
                    from PIL import Image
                    # Render page to image
                    pix = page.get_pixmap()
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    text = pytesseract.image_to_string(img)
                
                text_parts.append(f"--- Page {page_num + 1} ---\n{text}")
        
        return "\n".join(text_parts)
    
    def _ocr_image(self, image_path: str) -> str:
        """OCR an image file."""
        import pytesseract
        from PIL import Image
        
        img = Image.open(image_path)
        return pytesseract.image_to_string(img)


def extract_from_text(text: str, source_file: str = "unknown") -> DocumentExtractionResult:
    """
    Convenience function to extract from text.
    
    Args:
        text: Document text
        source_file: Source file reference
        
    Returns:
        DocumentExtractionResult
    """
    extractor = LegalDocumentExtractor()
    return extractor.extract_from_text(text, source_file)


def extract_from_pdf(pdf_path: str) -> DocumentExtractionResult:
    """
    Convenience function to extract from PDF.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        DocumentExtractionResult
    """
    extractor = LegalDocumentExtractor()
    return extractor.extract_from_pdf(pdf_path)


def process_directory(input_dir: str, output_excel: str,
                      extensions: tuple = ('.pdf', '.jpg', '.jpeg', '.png')) -> list[DocumentExtractionResult]:
    """
    Process all documents in a directory.
    
    Args:
        input_dir: Directory containing documents
        output_excel: Path to output Excel file
        extensions: File extensions to process
        
    Returns:
        List of DocumentExtractionResult
    """
    extractor = LegalDocumentExtractor()
    writer = ExcelWriter()
    results = []
    
    input_path = Path(input_dir)
    
    for file_path in input_path.iterdir():
        if file_path.suffix.lower() not in extensions:
            continue
        
        try:
            if file_path.suffix.lower() == '.pdf':
                result = extractor.extract_from_pdf(str(file_path))
            else:
                result = extractor.extract_from_image(str(file_path))
            
            results.append(result)
            
            # Add to Excel writer
            writer.add_extraction_result(
                source_file=str(file_path.name),
                extractions=result.to_dict(),
                confidence_scores=result.confidence_scores,
            )
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            continue
    
    # Write Excel output
    writer.write(output_excel)
    
    return results


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Legal PDF Extractor v5")
    parser.add_argument("input", help="Input file or directory")
    parser.add_argument("-o", "--output", help="Output Excel file", default="extraction_results.xlsx")
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    
    if input_path.is_file():
        # Process single file
        extractor = LegalDocumentExtractor()
        
        if input_path.suffix.lower() == '.pdf':
            result = extractor.extract_from_pdf(str(input_path))
        else:
            result = extractor.extract_from_image(str(input_path))
        
        print(f"Results for {input_path.name}:")
        print(f"  Case Number: {result.case_number}")
        print(f"  Filing Date: {result.filing_date}")
        print(f"  State: {result.state}")
        print(f"  County: {result.county}")
        print(f"  Court: {result.court}")
        print(f"  Defendant: {result.defendant_name}")
        print(f"  Amount: ${result.amount:,.2f}" if result.amount else "  Amount: None")
        print(f"  Overall Confidence: {result.overall_confidence:.1f}%")
        print(f"  Needs Review: {result.needs_review}")
        
    elif input_path.is_dir():
        # Process directory
        results = process_directory(str(input_path), args.output)
        print(f"Processed {len(results)} documents. Results saved to {args.output}")
    
    else:
        print(f"Error: {args.input} is not a valid file or directory")

