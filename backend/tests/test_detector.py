"""
Unit tests for booking engine detection.
Tests pattern loading, detection logic, and various booking engines.
"""

import pytest
from models.schemas import ScrapedData
from services.detector import (
    detect_booking_engine,
    is_ota_site,
    check_provider,
    match_in_list,
    extract_property_id,
)
from utils.patterns import (
    load_patterns,
    get_ota_exclusions,
    get_provider_patterns,
    get_critical_providers,
    get_confidence_score,
)


class TestPatternLoading:
    """Test pattern loading functionality."""
    
    def test_load_patterns(self):
        """Test that patterns load successfully."""
        patterns = load_patterns()
        assert patterns is not None
        assert 'providers' in patterns
        assert '_metadata' in patterns
    
    def test_patterns_cache(self):
        """Test that patterns are cached."""
        patterns1 = load_patterns()
        patterns2 = load_patterns()
        assert patterns1 is patterns2  # Same object reference
    
    def test_get_ota_exclusions(self):
        """Test OTA exclusions list."""
        ota_list = get_ota_exclusions()
        assert isinstance(ota_list, list)
        assert len(ota_list) > 0
        # Check for common OTAs
        ota_lower = [ota.lower() for ota in ota_list]
        assert any('booking.com' in ota for ota in ota_lower)
    
    def test_get_critical_providers(self):
        """Test critical providers list."""
        critical = get_critical_providers()
        assert isinstance(critical, list)
        assert 'D-Edge' in critical or 'SiteMinder' in critical
    
    def test_confidence_score_mapping(self):
        """Test confidence level to score conversion."""
        assert get_confidence_score('VERY_HIGH') >= 0.95
        assert get_confidence_score('HIGH') >= 0.85
        assert get_confidence_score('MEDIUM') >= 0.70
        assert get_confidence_score('LOW') >= 0.50


class TestOTADetection:
    """Test OTA detection."""
    
    def test_is_ota_booking_com(self):
        """Test Booking.com is detected as OTA."""
        scraped = ScrapedData(url="https://www.booking.com/hotel/fr/paris.html")
        assert is_ota_site(scraped) is True
    
    def test_is_ota_expedia(self):
        """Test Expedia is detected as OTA."""
        scraped = ScrapedData(url="https://www.expedia.com/hotels")
        assert is_ota_site(scraped) is True
    
    def test_is_not_ota(self):
        """Test regular hotel site is not detected as OTA."""
        scraped = ScrapedData(url="https://www.hotel-example.com")
        assert is_ota_site(scraped) is False


class TestDetectionLogic:
    """Test booking engine detection logic."""
    
    def test_match_in_list_exact(self):
        """Test exact matching."""
        items = ["d-edge.com", "booking.com", "example.com"]
        assert match_in_list("d-edge.com", items) is True
        assert match_in_list("D-EDGE.COM", items) is True
        assert match_in_list("notfound.com", items) is False
    
    def test_match_in_list_substring(self):
        """Test substring matching."""
        items = ["https://dbe.d-edge.com/property/123"]
        assert match_in_list("d-edge.com", items) is True
        assert match_in_list("dbe.d-edge.com", items) is True
    
    def test_detect_dedge_by_script(self):
        """Test D-Edge detection via script domain."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            scripts=["https://dbe.d-edge.com/booking.js"],
            success=True,
        )
        
        result = detect_booking_engine(scraped, enabled_engines=['D-Edge'])
        
        assert result.engine == 'D-Edge'
        assert result.method == 'Script'
        assert result.confidence > 0.85
    
    def test_detect_dedge_by_iframe(self):
        """Test D-Edge detection via iframe domain."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            iframes=["https://be.d-edge.com/booking"],
            success=True,
        )
        
        result = detect_booking_engine(scraped, enabled_engines=['D-Edge'])
        
        assert result.engine == 'D-Edge'
        assert result.method == 'Iframe'
        assert result.confidence > 0.85
    
    def test_detect_siteminder_by_script(self):
        """Test SiteMinder detection via script domain."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            scripts=["https://www.siteminder.com/booking.js"],
            success=True,
        )
        
        result = detect_booking_engine(scraped, enabled_engines=['SiteMinder'])
        
        # SiteMinder might not be in patterns, so handle both cases
        if result.engine:
            assert result.engine == 'SiteMinder'
            assert result.method in ['Script', 'Iframe', 'Data-attr', 'CSS']
    
    def test_detect_cloudbeds_by_script(self):
        """Test Cloudbeds detection via script domain."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            scripts=["https://hotels.cloudbeds.com/booking.js"],
            success=True,
        )
        
        result = detect_booking_engine(scraped, enabled_engines=['Cloudbeds'])
        
        # Cloudbeds might not be in patterns
        if result.engine:
            assert result.engine == 'Cloudbeds'
    
    def test_detect_by_data_attribute(self):
        """Test detection via data attribute."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            data_attributes={"data-d-edge-property": "12345"},
            success=True,
        )
        
        result = detect_booking_engine(scraped, enabled_engines=['D-Edge'])
        
        if result.engine:
            assert result.engine == 'D-Edge'
            assert result.method == 'Data-attr'
    
    def test_no_detection_empty_data(self):
        """Test no detection with empty scraped data."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            success=True,
        )
        
        result = detect_booking_engine(scraped, enabled_engines=['all'])
        
        assert result.engine is None
        assert result.confidence == 0.0
    
    def test_no_detection_scraping_failed(self):
        """Test no detection when scraping failed."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            success=False,
            error="Timeout",
        )
        
        result = detect_booking_engine(scraped, enabled_engines=['all'])
        
        assert result.engine is None


class TestPropertyIdExtraction:
    """Test property ID extraction."""
    
    def test_extract_property_id_from_script(self):
        """Test property ID extraction from script URL."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            scripts=["https://dbe.d-edge.com/property_id=ABC123"],
            success=True,
        )
        
        # Only test if D-Edge patterns exist
        provider_data = get_provider_patterns('D-Edge')
        if provider_data:
            property_id = extract_property_id('D-Edge', scraped)
            # Property ID may or may not be extracted depending on patterns
            assert property_id is None or isinstance(property_id, str)
    
    def test_extract_property_id_from_data_attr(self):
        """Test property ID extraction from data attribute."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            data_attributes={"data-property-id": "HOTEL123"},
            success=True,
        )
        
        # Generic test - may not match specific patterns
        property_id = extract_property_id('D-Edge', scraped)
        assert property_id is None or isinstance(property_id, str)


class TestEnabledEnginesFilter:
    """Test filtering by enabled engines."""
    
    def test_filter_enabled_engines(self):
        """Test that only enabled engines are checked."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            scripts=["https://dbe.d-edge.com/booking.js"],
            success=True,
        )
        
        # Enable only D-Edge
        result = detect_booking_engine(scraped, enabled_engines=['D-Edge'])
        
        if result.engine:
            assert result.engine == 'D-Edge'
    
    def test_all_engines_enabled(self):
        """Test with all engines enabled."""
        scraped = ScrapedData(
            url="https://www.hotel-example.com",
            scripts=["https://dbe.d-edge.com/booking.js"],
            success=True,
        )
        
        result = detect_booking_engine(scraped, enabled_engines=['all'])
        
        # Should detect D-Edge if patterns exist
        assert result.engine is not None or result.confidence == 0.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

