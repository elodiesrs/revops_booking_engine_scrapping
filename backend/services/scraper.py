"""
Optimized web scraping service with intelligent domain extraction.
Uses httpx for async HTTP requests and BeautifulSoup for HTML parsing.
"""

import httpx
import logging
from bs4 import BeautifulSoup
from typing import Dict, List, Set
from urllib.parse import urlparse, urljoin
from models.schemas import ScrapedData
from config import settings
from utils.domain_matcher import DomainMatcher, get_domain_matcher

logger = logging.getLogger(__name__)


async def scrape_url(url: str) -> ScrapedData:
    """
    Scrape a hotel website and extract booking engine indicators.
    
    Optimizations:
    - Intelligent domain extraction with normalization
    - Base domain + subdomain variants
    - Deduplication
    - Better error handling
    
    Args:
        url: The hotel website URL to scrape
    
    Returns:
        ScrapedData object containing extracted information
    """
    logger.info(f"Starting scrape for: {url}")
    
    # Initialize result
    scraped = ScrapedData(url=url)
    matcher = get_domain_matcher()
    
    try:
        # Configure HTTP client with enhanced headers
        async with httpx.AsyncClient(
            timeout=settings.scraper_timeout,
            follow_redirects=True,
            headers={
                'User-Agent': settings.scraper_user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9,fr;q=0.8,de;q=0.7,es;q=0.6',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
            }
        ) as client:
            
            # Make request
            response = await client.get(url)
            response.raise_for_status()
            
            # Get HTML content
            html = response.text
            scraped.html = html
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(html, 'lxml')
            
            # Extract script domains (OPTIMIZED)
            scraped.scripts = extract_script_domains_optimized(soup, url, matcher)
            logger.debug(f"Found {len(scraped.scripts)} script domain variants")
            
            # Extract iframe domains (OPTIMIZED)
            scraped.iframes = extract_iframe_domains_optimized(soup, url, matcher)
            logger.debug(f"Found {len(scraped.iframes)} iframe domain variants")
            
            # Extract data attributes
            scraped.data_attributes = extract_data_attributes(soup)
            logger.debug(f"Found {len(scraped.data_attributes)} data attributes")
            
            # Extract CSS classes
            scraped.css_classes = extract_css_classes_optimized(soup)
            logger.debug(f"Found {len(scraped.css_classes)} unique CSS classes")
            
            scraped.success = True
            logger.info(f"Successfully scraped: {url}")
            
    except httpx.TimeoutException:
        error_msg = f"Timeout after {settings.scraper_timeout}s"
        logger.warning(f"Scraping timeout for {url}: {error_msg}")
        scraped.success = False
        scraped.error = error_msg
        
    except httpx.HTTPStatusError as e:
        error_msg = f"HTTP {e.response.status_code}"
        logger.warning(f"HTTP error for {url}: {error_msg}")
        scraped.success = False
        scraped.error = error_msg
        
    except httpx.RequestError as e:
        error_msg = f"Request error: {str(e)}"
        logger.warning(f"Request error for {url}: {error_msg}")
        scraped.success = False
        scraped.error = error_msg
        
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(f"Unexpected error scraping {url}: {error_msg}", exc_info=True)
        scraped.success = False
        scraped.error = error_msg
    
    return scraped


def extract_script_domains_optimized(
    soup: BeautifulSoup,
    base_url: str,
    matcher: DomainMatcher
) -> List[str]:
    """
    Extract and normalize domains from script src attributes.
    
    OPTIMIZATIONS:
    - Extracts full domain, base domain, and all variants
    - Normalizes domains (removes www, protocols)
    - Deduplicates automatically
    
    Args:
        soup: BeautifulSoup parsed HTML
        base_url: Base URL for resolving relative URLs
        matcher: DomainMatcher instance
    
    Returns:
        List of unique normalized domain variants
    """
    all_domains: Set[str] = set()
    
    for script in soup.find_all('script', src=True):
        src = script.get('src', '').strip()
        if not src:
            continue
        
        # Resolve relative URLs
        src = resolve_url(src, base_url)
        
        # Extract domain and all its variants
        try:
            parsed = urlparse(src)
            if parsed.netloc:
                # Use DomainMatcher to get all variants
                variants = matcher.get_all_domain_variants(parsed.netloc)
                all_domains.update(variants)
                
                # Also add the full URL for regex matching
                all_domains.add(src.lower())
        except Exception as e:
            logger.debug(f"Error parsing script URL {src}: {e}")
    
    return sorted(list(all_domains))  # Sort for consistent ordering


def extract_iframe_domains_optimized(
    soup: BeautifulSoup,
    base_url: str,
    matcher: DomainMatcher
) -> List[str]:
    """
    Extract and normalize domains from iframe src attributes.
    
    Args:
        soup: BeautifulSoup parsed HTML
        base_url: Base URL for resolving relative URLs
        matcher: DomainMatcher instance
    
    Returns:
        List of unique normalized domain variants
    """
    all_domains: Set[str] = set()
    
    for iframe in soup.find_all('iframe', src=True):
        src = iframe.get('src', '').strip()
        if not src:
            continue
        
        # Resolve relative URLs
        src = resolve_url(src, base_url)
        
        # Extract domain and all its variants
        try:
            parsed = urlparse(src)
            if parsed.netloc:
                variants = matcher.get_all_domain_variants(parsed.netloc)
                all_domains.update(variants)
                
                # Also add the full URL
                all_domains.add(src.lower())
        except Exception as e:
            logger.debug(f"Error parsing iframe URL {src}: {e}")
    
    return sorted(list(all_domains))


def extract_data_attributes(soup: BeautifulSoup) -> Dict[str, str]:
    """
    Extract data-* attributes from all HTML elements.
    OPTIMIZED: Focus on booking-related attributes first.
    
    Args:
        soup: BeautifulSoup parsed HTML
    
    Returns:
        Dict mapping data attribute names to their values
    """
    data_attrs: Dict[str, str] = {}
    
    # Priority keywords for booking engines
    priority_keywords = [
        'booking', 'reservation', 'engine', 'widget',
        'property', 'hotel', 'channel', 'ibe'
    ]
    
    # First pass: Priority elements (body, main containers)
    priority_elements = soup.find_all(['body', 'main', 'div'], class_=True, limit=50)
    
    for element in priority_elements:
        for attr, value in element.attrs.items():
            if attr.startswith('data-'):
                key = attr.lower()
                str_value = str(value)[:200]  # Truncate long values
                
                # Prioritize booking-related attributes
                if any(kw in key for kw in priority_keywords):
                    data_attrs[key] = str_value
                elif key not in data_attrs:  # Don't overwrite priority attrs
                    data_attrs[key] = str_value
    
    # Second pass: All other elements (if we haven't found much)
    if len(data_attrs) < 10:
        for element in soup.find_all(True, limit=200):
            for attr, value in element.attrs.items():
                if attr.startswith('data-'):
                    key = attr.lower()
                    if key not in data_attrs:
                        str_value = str(value)[:200]
                        data_attrs[key] = str_value
    
    return data_attrs


def extract_css_classes_optimized(soup: BeautifulSoup) -> List[str]:
    """
    Extract unique CSS classes, prioritizing booking-related ones.
    
    OPTIMIZATION: Filter out common framework classes to reduce noise.
    
    Args:
        soup: BeautifulSoup parsed HTML
    
    Returns:
        List of unique CSS class names
    """
    classes: Set[str] = set()
    
    # Booking-related keywords
    relevant_keywords = [
        'book', 'reserv', 'engine', 'widget', 'ibe',
        'hotel', 'property', 'channel', 'availability'
    ]
    
    # Common framework classes to ignore (reduce noise)
    ignore_patterns = {
        'col-', 'row', 'container', 'btn-', 'text-', 'bg-',
        'px-', 'py-', 'mt-', 'mb-', 'ml-', 'mr-', 'mx-', 'my-',
        'flex', 'grid', 'hidden', 'block', 'inline',
    }
    
    for element in soup.find_all(True):
        element_classes = element.get('class', [])
        
        if isinstance(element_classes, list):
            for cls in element_classes:
                if cls:
                    cls_lower = cls.lower()
                    
                    # Skip common framework classes
                    if any(cls_lower.startswith(pattern) for pattern in ignore_patterns):
                        continue
                    
                    # Prioritize booking-related classes
                    if any(kw in cls_lower for kw in relevant_keywords):
                        classes.add(cls_lower)
                    elif len(classes) < 500:  # Limit total classes
                        classes.add(cls_lower)
        
        elif isinstance(element_classes, str):
            for cls in element_classes.split():
                if cls:
                    cls_lower = cls.lower()
                    if not any(cls_lower.startswith(pattern) for pattern in ignore_patterns):
                        classes.add(cls_lower)
    
    return sorted(list(classes))


def resolve_url(url: str, base_url: str) -> str:
    """
    Resolve relative URL to absolute URL.
    
    Args:
        url: URL to resolve (may be relative)
        base_url: Base URL for resolution
    
    Returns:
        Absolute URL string
    """
    url = url.strip()
    
    # Protocol-relative URL
    if url.startswith('//'):
        return 'https:' + url
    
    # Absolute path
    if url.startswith('/'):
        return urljoin(base_url, url)
    
    # Relative path
    if not url.startswith(('http://', 'https://')):
        return urljoin(base_url, url)
    
    # Already absolute
    return url


async def scrape_with_booking_page_fallback(url: str) -> tuple:
    """
    Scrape avec fallback sur la page de booking si nécessaire.
    
    Stratégie :
    1. Scrape la page d'accueil
    2. Si aucune URL de booking externe n'est détectée, chercher une page de booking interne
    3. Scraper cette page de booking
    
    Args:
        url: URL de l'hôtel
    
    Returns:
        Tuple (homepage_data, booking_page_data)
        booking_page_data est None si aucune page de booking n'a été scrapée
    """
    from utils.booking_url_finder import find_booking_urls
    
    logger.info(f"🔄 Scraping avec fallback pour: {url}")
    
    # 1. Scrape homepage
    homepage_data = await scrape_url(url)
    
    if not homepage_data.success:
        logger.warning(f"Homepage scraping failed for {url}")
        return homepage_data, None
    
    # 2. Chercher URLs de booking
    soup = BeautifulSoup(homepage_data.html, 'lxml')
    booking_urls = find_booking_urls(soup, url)
    
    if not booking_urls:
        logger.info(f"Aucune URL de booking trouvée pour {url}")
        return homepage_data, None
    
    # 3. Scraper la première URL de booking (externe prioritaire)
    booking_url = booking_urls[0]
    logger.info(f"📄 Scraping de la page de booking: {booking_url}")
    
    booking_page_data = await scrape_url(booking_url)
    
    return homepage_data, booking_page_data