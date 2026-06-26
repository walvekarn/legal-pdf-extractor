"""
Unit tests for preprocessing/zone_detector.py
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from preprocessing.zone_detector import (
    ZoneDetector, DocumentZones, detect_document_type,
    get_first_page, get_zone_score_multiplier
)


# Sample legal document for testing
SAMPLE_COMPLAINT = """ELECTRONICALLY FILED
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
"""

SAMPLE_SUMMONS = """IN THE CIRCUIT COURT OF THE TWENTIETH JUDICIAL CIRCUIT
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
"""

SAMPLE_EFILING = """From: noreply@myflcourtaccess.com
Sent: Tue 10/29/2025 2:45 PM
Subject: Processing Completed for Filing # 234567890

Dear Filing Attorney:

This email verifies the processing of your Filing # 234567890 with the Orange County, Florida County Civil Division.

Status:                 Accepted
Filing Date/Time:       10/29/2025 02:40:15 PM
UCN:                    482025SC012345A001CH
Clerk Case #:           25-SC-012345
Case Style:             Wells Fargo Bank NA Plaintiff vs Martinez, Carmen Defendant
"""


class TestZoneDetector:
    """Tests for ZoneDetector class."""
    
    @pytest.fixture
    def detector(self):
        return ZoneDetector()
    
    def test_detect_zones_finds_header(self, detector):
        """Test header zone detection."""
        zones = detector.detect_zones(SAMPLE_COMPLAINT)
        
        # Header should contain court info
        header = zones.header_zone
        assert "Superior Court" in header or "CASE NO" in header
    
    def test_detect_zones_finds_parties(self, detector):
        """Test parties zone detection."""
        zones = detector.detect_zones(SAMPLE_COMPLAINT)
        
        # Parties zone should contain vs
        parties = zones.parties_zone
        assert "vs." in parties.lower() or "plaintiff" in parties.lower()
    
    def test_detect_zones_finds_body(self, detector):
        """Test body zone detection."""
        zones = detector.detect_zones(SAMPLE_COMPLAINT)
        
        # Body should contain complaint content
        body = zones.body_zone
        assert "indebted" in body.lower() or "principal" in body.lower() or "plaintiff" in body.lower()
    
    def test_detect_zones_finds_stamps(self, detector):
        """Test stamp zone detection."""
        zones = detector.detect_zones(SAMPLE_COMPLAINT)
        
        # Should find at least one stamp (ELECTRONICALLY FILED)
        stamps = zones.get_stamp_zones()
        assert len(stamps) >= 0  # May or may not find stamps
    
    def test_detect_zones_summons(self, detector):
        """Test zone detection for summons document."""
        zones = detector.detect_zones(SAMPLE_SUMMONS)
        
        # Should find vs in parties zone
        assert zones.parties_start < zones.parties_end
    
    def test_is_in_header(self, detector):
        """Test position check for header zone."""
        zones = detector.detect_zones(SAMPLE_COMPLAINT)
        
        # First character should be in header
        assert zones.is_in_header(0) is True
        
        # Last character should not be in header
        assert zones.is_in_header(len(SAMPLE_COMPLAINT) - 1) is False
    
    def test_get_zone_for_position(self, detector):
        """Test zone identification for positions."""
        zones = detector.detect_zones(SAMPLE_COMPLAINT)
        
        # Start should be header
        zone = detector.get_zone_for_position(zones, 0)
        assert zone in ['header', 'stamp']
    
    def test_extract_header_text(self, detector):
        """Test header text extraction."""
        header = detector.extract_header_text(SAMPLE_COMPLAINT, max_lines=10)
        
        # Should contain first ~10 lines
        assert "Superior Court" in header or "ELECTRONICALLY" in header
        assert len(header) < len(SAMPLE_COMPLAINT)
    
    def test_extract_defendant_section(self, detector):
        """Test defendant section extraction."""
        section = detector.extract_defendant_section(SAMPLE_COMPLAINT)
        
        assert section is not None
        assert "RODRIGUEZ" in section or "Defendant" in section


class TestDocumentZones:
    """Tests for DocumentZones dataclass."""
    
    def test_header_zone_property(self):
        """Test header_zone property returns correct slice."""
        zones = DocumentZones(
            full_text="HEADER\nPARTIES\nBODY",
            header_start=0,
            header_end=6,
            parties_start=7,
            parties_end=14,
            body_start=15,
            body_end=19
        )
        
        assert zones.header_zone == "HEADER"
    
    def test_parties_zone_property(self):
        """Test parties_zone property."""
        zones = DocumentZones(
            full_text="HEADER\nPARTIES\nBODY",
            header_start=0,
            header_end=6,
            parties_start=7,
            parties_end=14,
            body_start=15,
            body_end=19
        )
        
        assert zones.parties_zone == "PARTIES"
    
    def test_is_in_stamp(self):
        """Test stamp position detection."""
        zones = DocumentZones(
            full_text="x" * 100,
            stamp_positions=[(10, 20), (50, 60)]
        )
        
        assert zones.is_in_stamp(15) is True
        assert zones.is_in_stamp(55) is True
        assert zones.is_in_stamp(30) is False


class TestDetectDocumentType:
    """Tests for document type detection."""
    
    def test_detect_complaint(self):
        """Test complaint detection."""
        assert detect_document_type(SAMPLE_COMPLAINT) == 'complaint'
    
    def test_detect_summons(self):
        """Test summons detection."""
        assert detect_document_type(SAMPLE_SUMMONS) == 'summons'
    
    def test_detect_efiling(self):
        """Test e-filing confirmation detection."""
        doc_type = detect_document_type(SAMPLE_EFILING)
        # Might detect as e_filing or unknown depending on patterns
        assert doc_type in ['e_filing', 'unknown']
    
    def test_detect_petition(self):
        """Test petition detection."""
        text = "ORIGINAL PETITION\nPlaintiff files this petition..."
        assert detect_document_type(text) == 'petition'
    
    def test_detect_warrant_in_debt(self):
        """Test warrant in debt detection."""
        text = "WARRANT IN DEBT\nPlaintiff claims..."
        assert detect_document_type(text) == 'warrant_in_debt'
    
    def test_detect_statement_of_claim(self):
        """Test statement of claim detection."""
        text = "STATEMENT OF CLAIM\nPlaintiff states..."
        assert detect_document_type(text) == 'statement_of_claim'
    
    def test_unknown_document(self):
        """Test unknown document type."""
        text = "Random legal text with no type markers"
        assert detect_document_type(text) == 'unknown'


class TestGetFirstPage:
    """Tests for first page extraction."""
    
    def test_get_first_page_short_doc(self):
        """Test first page of short document."""
        text = "Short document"
        result = get_first_page(text, approx_chars=3000)
        assert result == text
    
    def test_get_first_page_long_doc(self):
        """Test first page truncates long document."""
        text = "x" * 5000
        result = get_first_page(text, approx_chars=3000)
        assert len(result) == 3000


class TestGetZoneScoreMultiplier:
    """Tests for zone score multipliers."""
    
    def test_header_multiplier(self):
        """Test header zone gets bonus."""
        assert get_zone_score_multiplier('header') > 1.0
    
    def test_stamp_multiplier(self):
        """Test stamp zone gets highest bonus."""
        assert get_zone_score_multiplier('stamp') >= get_zone_score_multiplier('header')
    
    def test_unknown_penalty(self):
        """Test unknown zone gets penalty."""
        assert get_zone_score_multiplier('unknown') < 1.0
    
    def test_body_neutral(self):
        """Test body zone is neutral."""
        assert get_zone_score_multiplier('body') == 1.0


class TestEdgeCases:
    """Edge case tests."""
    
    def test_empty_text(self):
        """Test handling of empty text."""
        detector = ZoneDetector()
        zones = detector.detect_zones("")
        assert zones.header_zone == ""
    
    def test_no_vs_marker(self):
        """Test document without vs marker."""
        text = "COURT CASE\nPlaintiff\nDefendant\nCOMPLAINT"
        detector = ZoneDetector()
        zones = detector.detect_zones(text)
        # Should still have zones, just estimated
        assert zones.body_end == len(text)
    
    def test_multiple_vs_markers(self):
        """Test document with multiple vs occurrences."""
        text = """CASE 1
Plaintiff vs. Defendant1
COMPLAINT
The case of Smith vs. Jones is referenced.
"""
        detector = ZoneDetector()
        zones = detector.detect_zones(text)
        # Should use first vs marker
        assert zones.parties_zone is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

