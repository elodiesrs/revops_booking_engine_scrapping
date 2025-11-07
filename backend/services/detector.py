"""
Optimized booking engine detection service with advanced pattern matching.
"""

import re
import logging
from typing import Optional, Dict, List, Tuple
from functools import lru_cache
from models.schemas import ScrapedData, AnalysisResponse
from utils.debug import log_scraped_data_summary, log_detection_analysis
from config import settings
from utils.patterns import (
    get_ota_exclusions,
    get_provider_patterns,
    get_all_providers,
    get_critical_providers,
    get_high_priority_providers,
    get_confidence_score,
)
from utils.domain_matcher import get_domain_matcher
from utils.url_detector import quick_detect_by_url

logger = logging.getLogger(__name__)

# Pre-compile regex patterns for performance
_compiled_regexes: Dict[str, re.Pattern] = {}


def get_compiled_regex(pattern: str) -> Optional[re.Pattern]:
    """
    Get or compile a regex pattern with caching.
    
    Args:
        pattern: Regex pattern string
    
    Returns:
        Compiled regex or None if invalid
    """
    if pattern in _compiled_regexes:
        return _compiled_regexes[pattern]
    
    try:
        compiled = re.compile(pattern, re.IGNORECASE)
        _compiled_regexes[pattern] = compiled
        return compiled
    except re.error as e:
        logger.warning(f"Invalid regex pattern {pattern}: {e}")
        return None


def detect_booking_engine(
    scraped_data: ScrapedData,
    enabled_engines: List[str],
    booking_page_data: Optional[ScrapedData] = None
) -> AnalysisResponse:
    """
    Detect booking engine with advanced matching and scoring.
    
    WORKFLOW 2025-11-07:
    1. Check OTA exclusions
    2. Quick URL detection (si booking_page_data disponible)
    3. Detection classique sur homepage
    4. Retry sur booking page si confidence faible OU méthode CSS
    
    Args:
        scraped_data: ScrapedData object from scraper (homepage)
        enabled_engines: List of engine IDs to check
        booking_page_data: Optional ScrapedData from booking page
    
    Returns:
        AnalysisResponse with detection results
    """
    url = scraped_data.url
    logger.info(f"Starting detection for: {url}")

    # Debug mode: Log scraped data
    if settings.debug_scraping:
        log_scraped_data_summary(scraped_data)
    
    # Default response (no engine detected)
    result = AnalysisResponse(
        url=url,
        engine=None,
        method=None,
        confidence=0.0,
        propertyId=None,
    )
    
    # If scraping failed, return early
    if not scraped_data.success:
        logger.warning(f"Scraping failed for {url}, cannot detect engine")
        return result
    
    # ==========================================
    # Step 1: Check OTA exclusions FIRST
    # ==========================================
    if is_ota_site(scraped_data):
        logger.info(f"{url} is an OTA site, skipping detection")
        return result
    
    # ==========================================
    # Step 2: Quick URL Detection (si booking page disponible)
    # ==========================================
    if booking_page_data and booking_page_data.url:
        quick_result = quick_detect_by_url(booking_page_data.url, min_confidence=0.85)
        
        if quick_result:
            provider_name, confidence = quick_result
            logger.info(f"🚀 Détection rapide par URL de booking: {provider_name} ({confidence:.0%})")
            
            # Extract property ID if possible
            property_id = extract_property_id(provider_name, booking_page_data)
            
            return AnalysisResponse(
                url=url,  # URL d'origine (homepage)
                engine=provider_name,
                method='URL_Pattern',
                confidence=confidence,
                propertyId=property_id,
            )
        else:
            logger.debug(f"Pas de match URL rapide pour: {booking_page_data.url[:80]}...")
    
    # ==========================================
    # Step 3: Détection classique sur homepage
    # ==========================================
    result = _try_detect_on_scraped_data(scraped_data, enabled_engines)
    
    # ==========================================
    # Step 4: Retry sur booking page si nécessaire
    # ==========================================
    # Conditions de retry:
    # - Confidence < 75% OU méthode CSS (peu fiable)
    # - ET booking_page_data existe et est valide
    # - ET ce n'est pas un domaine exclu (réseaux sociaux)
    
    should_retry = (
        (result.confidence < 0.75 or result.method == 'CSS') and
        booking_page_data is not None and
        booking_page_data.success
    )
    
    if should_retry:
        from utils.booking_url_finder import is_excluded_domain
        
        # Vérifier que la page de booking n'est pas un réseau social
        if is_excluded_domain(booking_page_data.url):
            logger.info(f"⏭️  Page de booking exclue (réseau social), pas de 2ème détection")
            return result
        
        logger.info(f"🔄 Tentative de détection sur la page de booking (confidence homepage: {result.confidence:.0%}, method: {result.method})")
        
        if settings.debug_scraping:
            log_scraped_data_summary(booking_page_data)
        
        # IMPORTANT: Essayer d'abord quick_detect sur l'URL de la booking page
        # (au cas où elle n'aurait pas été testée en Step 2)
        quick_result = quick_detect_by_url(booking_page_data.url, min_confidence=0.75)
        
        if quick_result:
            provider_name, confidence = quick_result
            logger.info(f"🚀 Détection rapide par URL (2ème tentative): {provider_name} ({confidence:.0%})")
            
            # Extract property ID if possible
            property_id = extract_property_id(provider_name, booking_page_data)
            
            return AnalysisResponse(
                url=url,  # URL d'origine (homepage)
                engine=provider_name,
                method='URL_Pattern',
                confidence=confidence,
                propertyId=property_id,
            )
        
        # Si quick_detect ne trouve rien, faire détection classique
        booking_result = _try_detect_on_scraped_data(booking_page_data, enabled_engines)
        
        # Utiliser le meilleur résultat
        if booking_result.confidence > result.confidence:
            logger.info(f"✅ Meilleur résultat sur page de booking: {booking_result.engine} ({booking_result.confidence:.0%})")
            result = booking_result
            result.url = url  # Garder l'URL d'origine
    
    return result


def _try_detect_on_scraped_data(
    scraped_data: ScrapedData,
    enabled_engines: List[str]
) -> AnalysisResponse:
    """
    Logique de détection existante extraite dans une fonction séparée.
    
    Args:
        scraped_data: ScrapedData object
        enabled_engines: List of engine names to check
    
    Returns:
        AnalysisResponse with detection results
    """
    url = scraped_data.url
    
    # Get matcher instance
    matcher = get_domain_matcher()
    
    # Get all providers and filter by enabled engines
    all_providers = get_all_providers()
    
    if enabled_engines and enabled_engines != ['all']:
        providers_to_check = {
            name: data for name, data in all_providers.items()
            if _normalize_engine_id(name) in enabled_engines or name in enabled_engines
        }
    else:
        providers_to_check = all_providers
    
    logger.debug(f"Checking {len(providers_to_check)} enabled providers")
    
    # Step 2: Check CRITICAL providers first
    critical_providers = get_critical_providers()
    
    for provider_name in critical_providers:
        if provider_name not in providers_to_check:
            continue
        
        detection = check_provider_optimized(provider_name, scraped_data, matcher)
        
        # Early exit on very high confidence
        if detection and detection['confidence'] >= 0.90:
            logger.info(
                f"✅ CRITICAL match: {provider_name} "
                f"({detection['confidence']:.0%}, {detection['method']})"
            )
            return create_response(url, provider_name, detection, scraped_data)
    
    # Step 3: Check HIGH priority providers
    high_priority = get_high_priority_providers()
    
    for provider_name in high_priority:
        if provider_name in critical_providers or provider_name not in providers_to_check:
            continue
        
        detection = check_provider_optimized(provider_name, scraped_data, matcher)
        
        if detection and detection['confidence'] >= 0.85:
            logger.info(
                f"✅ HIGH match: {provider_name} "
                f"({detection['confidence']:.0%}, {detection['method']})"
            )
            return create_response(url, provider_name, detection, scraped_data)
    
    # Step 4: Check remaining providers (collect all matches)
    all_matches: List[Tuple[str, Dict]] = []
    
    for provider_name, provider_data in providers_to_check.items():
        if provider_name in critical_providers or provider_name in high_priority:
            continue
        
        detection = check_provider_optimized(provider_name, scraped_data, matcher)
        
        if detection and detection['confidence'] > 0.5:
            all_matches.append((provider_name, detection))
    
    # Return best match
    if all_matches:
        # Sort by confidence
        all_matches.sort(key=lambda x: x[1]['confidence'], reverse=True)
        provider_name, detection = all_matches[0]
        
        logger.info(
            f"✅ Match found: {provider_name} "
            f"({detection['confidence']:.0%}, {detection['method']})"
        )
        return create_response(url, provider_name, detection, scraped_data)
    
    logger.info(f"❌ No booking engine detected for {url}")
    
    # Debug mode: Log detection results
    if settings.debug_scraping:
        checked_providers = list(providers_to_check.keys())
        log_detection_analysis(url, None, {}, checked_providers)
    
    # Return empty result
    return AnalysisResponse(
        url=url,
        engine=None,
        method=None,
        confidence=0.0,
        propertyId=None,
    )


def check_provider_optimized(
    provider_name: str,
    scraped_data: ScrapedData,
    matcher
) -> Optional[Dict]:
    """
    Check provider with optimized matching algorithms.
    
    OPTIMIZATIONS:
    - Uses DomainMatcher for intelligent domain comparison
    - Weighted confidence scoring
    - Multiple match methods with score aggregation
    
    Args:
        provider_name: Name of provider to check
        scraped_data: ScrapedData object
        matcher: DomainMatcher instance
    
    Returns:
        Dict with detection info or None
    """
    provider_data = get_provider_patterns(provider_name)
    if not provider_data:
        return None
    
    detection_patterns = provider_data.get('detection_patterns', {})
    base_confidence = get_confidence_score(provider_data.get('confidence', 'LOW'))
    
    matches = []
    
    # Priority 1: Script domains (HIGHEST confidence)
    script_domains = detection_patterns.get('script_domains', [])
    if script_domains and scraped_data.scripts:
        for pattern in script_domains:
            matched, match_confidence, matched_value = matcher.matches_pattern(
                pattern,
                scraped_data.scripts
            )
            if matched:
                final_confidence = min(base_confidence * match_confidence, 0.99)
                matches.append({
                    'method': 'Script',
                    'confidence': final_confidence,
                    'matches': [matched_value],
                })
    
    # Priority 2: Iframe domains (HIGH confidence)
    iframe_domains = detection_patterns.get('iframe_domains', [])
    if iframe_domains and scraped_data.iframes:
        for pattern in iframe_domains:
            matched, match_confidence, matched_value = matcher.matches_pattern(
                pattern,
                scraped_data.iframes
            )
            if matched:
                final_confidence = min(base_confidence * match_confidence * 0.98, 0.99)
                matches.append({
                    'method': 'Iframe',
                    'confidence': final_confidence,
                    'matches': [matched_value],
                })
    
    # Priority 3: Data attributes (MEDIUM confidence)
    data_attributes = detection_patterns.get('data_attributes', [])
    if data_attributes and scraped_data.data_attributes:
        for attr_pattern in data_attributes:
            attr_lower = attr_pattern.lower().replace('data-', '')
            for attr_key in scraped_data.data_attributes.keys():
                if attr_lower in attr_key:
                    matches.append({
                        'method': 'Data-attr',
                        'confidence': base_confidence * 0.95,
                        'matches': [attr_key],
                    })
                    break
    
    # Priority 4: CSS classes (LOW-MEDIUM confidence)
    css_classes = detection_patterns.get('css_classes', [])
    if css_classes and scraped_data.css_classes:
        for css_pattern in css_classes:
            css_clean = css_pattern.lower().replace('.', '').replace('#', '')
            for css_class in scraped_data.css_classes:
                if css_clean in css_class or css_class in css_clean:
                    matches.append({
                        'method': 'CSS',
                        'confidence': base_confidence * 0.60,  # Réduit de 0.75 pour réduire faux positifs
                        'matches': [css_class],
                    })
                    break
    
    # Priority 5: Regex on HTML (FALLBACK)
    regex_main = detection_patterns.get('regex_main')
    if regex_main and scraped_data.html and not matches:
        compiled_regex = get_compiled_regex(regex_main)
        if compiled_regex and compiled_regex.search(scraped_data.html):
            matches.append({
                'method': 'Script',  # Assume script-based
                'confidence': max(base_confidence * 0.80, 0.50),
                'matches': ['regex'],
            })
    
    # Return best match
    if matches:
        # Sort by confidence and return highest
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        return matches[0]
    
    return None


def is_ota_site(scraped_data: ScrapedData) -> bool:
    """
    Check if URL is an OTA site.
    
    IMPROVED 2025-11-06: Exact match uniquement pour éviter faux positifs
    (ex: luxfairhotels.com ne doit PAS matcher hotels.com)
    """
    ota_domains = get_ota_exclusions()
    matcher = get_domain_matcher()
    
    url_domain = matcher.normalize_domain(scraped_data.url)
    
    for ota_domain in ota_domains:
        ota_normalized = matcher.normalize_domain(ota_domain)
        
        # EXACT MATCH ou SUBDOMAIN MATCH uniquement
        # ✅ "booking.com" match "booking.com" ou "www.booking.com"
        # ❌ "hotels.com" ne match PAS "luxfairhotels.com"
        if url_domain == ota_normalized or url_domain.endswith('.' + ota_normalized):
            return True
    
    return False


def create_response(
    url: str,
    provider_name: str,
    detection: Dict,
    scraped_data: ScrapedData
) -> AnalysisResponse:
    """Create AnalysisResponse from detection results."""
    property_id = extract_property_id(provider_name, scraped_data)
    
    return AnalysisResponse(
        url=url,
        engine=provider_name,
        method=detection['method'],
        confidence=detection['confidence'],
        propertyId=property_id,
    )


def extract_property_id(provider_name: str, scraped_data: ScrapedData) -> Optional[str]:
    """Extract property ID using provider-specific patterns."""
    provider_data = get_provider_patterns(provider_name)
    if not provider_data:
        return None
    
    property_id_config = provider_data.get('property_id_extraction', {})
    url_patterns = property_id_config.get('url_patterns', [])
    
    if not url_patterns:
        return None
    
    # Compile patterns
    compiled_patterns = []
    for pattern in url_patterns:
        compiled = get_compiled_regex(pattern)
        if compiled:
            compiled_patterns.append(compiled)
    
    # Try scripts and iframes
    all_urls = scraped_data.scripts + scraped_data.iframes
    
    for url in all_urls:
        for pattern in compiled_patterns:
            match = pattern.search(url)
            if match:
                try:
                    property_id = match.group(1)
                    logger.debug(f"Extracted property ID: {property_id}")
                    return property_id
                except IndexError:
                    continue
    
    # Try data attributes
    for attr_value in scraped_data.data_attributes.values():
        for pattern in compiled_patterns:
            match = pattern.search(attr_value)
            if match:
                try:
                    property_id = match.group(1)
                    logger.debug(f"Extracted property ID from data attr: {property_id}")
                    return property_id
                except IndexError:
                    continue
    
    return None


def _normalize_engine_id(name: str) -> str:
    """Normalize engine name to ID format (lowercase, dash-separated)."""
    return name.lower().replace(' ', '-').replace('_', '-')