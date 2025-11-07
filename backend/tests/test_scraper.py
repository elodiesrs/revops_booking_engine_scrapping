"""
Unit tests for web scraping functionality.
"""

import pytest
from bs4 import BeautifulSoup
from services.scraper import (
    extract_script_domains,
    extract_iframe_domains,
    extract_data_attributes,
    extract_css_classes,
    normalize_domain,
)


class TestDomainExtraction:
    """Test domain extraction from HTML."""
    
    def test_extract_script_domains_absolute(self):
        """Test extracting script domains with absolute URLs."""
        html = """
        <html>
            <head>
                <script src="https://d-edge.com/booking.js"></script>
                <script src="https://cdn.example.com/script.js"></script>
            </head>
        </html>
        """
        soup = BeautifulSoup(html, 'lxml')
        domains = extract_script_domains(soup, "https://example.com")
        
        assert len(domains) > 0
        assert any('d-edge.com' in d for d in domains)
    
    def test_extract_script_domains_protocol_relative(self):
        """Test extracting script domains with protocol-relative URLs."""
        html = """
        <html>
            <head>
                <script src="//cdn.example.com/script.js"></script>
            </head>
        </html>
        """
        soup = BeautifulSoup(html, 'lxml')
        domains = extract_script_domains(soup, "https://example.com")
        
        assert len(domains) > 0
        assert any('cdn.example.com' in d for d in domains)
    
    def test_extract_iframe_domains(self):
        """Test extracting iframe domains."""
        html = """
        <html>
            <body>
                <iframe src="https://booking.d-edge.com/"></iframe>
                <iframe src="https://widget.example.com/book"></iframe>
            </body>
        </html>
        """
        soup = BeautifulSoup(html, 'lxml')
        domains = extract_iframe_domains(soup, "https://example.com")
        
        assert len(domains) > 0
        assert any('d-edge.com' in d for d in domains)
    
    def test_extract_script_domains_empty(self):
        """Test extracting script domains from HTML with no scripts."""
        html = "<html><body>No scripts here</body></html>"
        soup = BeautifulSoup(html, 'lxml')
        domains = extract_script_domains(soup, "https://example.com")
        
        assert domains == []


class TestDataAttributeExtraction:
    """Test data attribute extraction."""
    
    def test_extract_data_attributes(self):
        """Test extracting data-* attributes."""
        html = """
        <html>
            <body>
                <div data-property-id="12345" data-engine="d-edge">
                    <button data-action="book">Book Now</button>
                </div>
            </body>
        </html>
        """
        soup = BeautifulSoup(html, 'lxml')
        attrs = extract_data_attributes(soup)
        
        assert 'data-property-id' in attrs
        assert 'data-engine' in attrs
        assert 'data-action' in attrs
        assert attrs['data-property-id'] == '12345'
    
    def test_extract_data_attributes_empty(self):
        """Test extracting data attributes from HTML with none."""
        html = "<html><body><div class='test'>No data attrs</div></body></html>"
        soup = BeautifulSoup(html, 'lxml')
        attrs = extract_data_attributes(soup)
        
        assert attrs == {}
    
    def test_extract_data_attributes_long_value(self):
        """Test that long data attribute values are truncated."""
        long_value = "a" * 300
        html = f'<html><body><div data-long="{long_value}"></div></body></html>'
        soup = BeautifulSoup(html, 'lxml')
        attrs = extract_data_attributes(soup)
        
        assert 'data-long' in attrs
        assert len(attrs['data-long']) <= 203  # 200 + "..."


class TestCSSClassExtraction:
    """Test CSS class extraction."""
    
    def test_extract_css_classes(self):
        """Test extracting CSS classes."""
        html = """
        <html>
            <body>
                <div class="booking-widget d-edge-booking">
                    <button class="btn btn-primary book-now">Book</button>
                </div>
            </body>
        </html>
        """
        soup = BeautifulSoup(html, 'lxml')
        classes = extract_css_classes(soup)
        
        assert 'booking-widget' in classes
        assert 'd-edge-booking' in classes
        assert 'btn' in classes
        assert 'btn-primary' in classes
    
    def test_extract_css_classes_case_insensitive(self):
        """Test that CSS classes are lowercase."""
        html = '<html><body><div class="BookingWidget D-EDGE"></div></body></html>'
        soup = BeautifulSoup(html, 'lxml')
        classes = extract_css_classes(soup)
        
        assert 'bookingwidget' in classes
        assert 'd-edge' in classes
    
    def test_extract_css_classes_empty(self):
        """Test extracting CSS classes from HTML with none."""
        html = "<html><body><div>No classes</div></body></html>"
        soup = BeautifulSoup(html, 'lxml')
        classes = extract_css_classes(soup)
        
        # May have some default classes from html/body tags
        assert isinstance(classes, list)


class TestDomainNormalization:
    """Test domain normalization."""
    
    def test_normalize_domain_with_www(self):
        """Test removing www. prefix."""
        assert normalize_domain("www.example.com") == "example.com"
        assert normalize_domain("WWW.EXAMPLE.COM") == "example.com"
    
    def test_normalize_domain_with_protocol(self):
        """Test removing protocol."""
        assert normalize_domain("https://example.com") == "example.com"
        assert normalize_domain("http://www.example.com") == "example.com"
    
    def test_normalize_domain_lowercase(self):
        """Test conversion to lowercase."""
        assert normalize_domain("EXAMPLE.COM") == "example.com"
        assert normalize_domain("Example.Com") == "example.com"
    
    def test_normalize_domain_already_normalized(self):
        """Test already normalized domain."""
        assert normalize_domain("example.com") == "example.com"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

