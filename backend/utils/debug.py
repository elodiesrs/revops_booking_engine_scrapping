"""
Debug utilities for analyzing scraping and detection results.
"""

import logging
from typing import Dict, List
from models.schemas import ScrapedData

logger = logging.getLogger(__name__)


def log_scraped_data_summary(scraped_data: ScrapedData):
    """
    Log a detailed summary of scraped data.
    Useful for debugging detection issues.
    
    Args:
        scraped_data: ScrapedData object to analyze
    """
    url = scraped_data.url
    
    logger.info("=" * 80)
    logger.info(f"🔍 DEBUG SCRAPING: {url}")
    logger.info("=" * 80)
    
    # Scripts
    logger.info(f"\n📜 SCRIPTS ({len(scraped_data.scripts)} found):")
    if scraped_data.scripts:
        # Show first 10
        for i, script in enumerate(scraped_data.scripts[:10], 1):
            logger.info(f"  {i}. {script}")
        if len(scraped_data.scripts) > 10:
            logger.info(f"  ... and {len(scraped_data.scripts) - 10} more")
    else:
        logger.info("  (none found)")
    
    # Iframes
    logger.info(f"\n🖼️  IFRAMES ({len(scraped_data.iframes)} found):")
    if scraped_data.iframes:
        for i, iframe in enumerate(scraped_data.iframes, 1):
            logger.info(f"  {i}. {iframe}")
    else:
        logger.info("  (none found)")
    
    # Data attributes
    logger.info(f"\n🏷️  DATA ATTRIBUTES ({len(scraped_data.data_attributes)} found):")
    if scraped_data.data_attributes:
        # Filter booking-related
        booking_attrs = {
            k: v for k, v in scraped_data.data_attributes.items()
            if any(keyword in k.lower() for keyword in [
                'book', 'reserv', 'engine', 'widget', 'hotel', 
                'property', 'channel', 'ibe'
            ])
        }
        
        if booking_attrs:
            logger.info("  Booking-related attributes:")
            for key, value in list(booking_attrs.items())[:10]:
                logger.info(f"    • {key}: {value[:80]}...")
        
        # Show first 5 others
        other_attrs = {k: v for k, v in scraped_data.data_attributes.items() 
                      if k not in booking_attrs}
        if other_attrs:
            logger.info("  Other attributes (first 5):")
            for key, value in list(other_attrs.items())[:5]:
                logger.info(f"    • {key}: {value[:80]}...")
    else:
        logger.info("  (none found)")
    
    # CSS Classes
    logger.info(f"\n🎨 CSS CLASSES ({len(scraped_data.css_classes)} total):")
    booking_classes = [
        cls for cls in scraped_data.css_classes
        if any(keyword in cls.lower() for keyword in [
            'book', 'reserv', 'engine', 'widget', 'ibe', 
            'hotel', 'property', 'channel'
        ])
    ]
    
    if booking_classes:
        logger.info("  Booking-related classes:")
        for cls in booking_classes[:15]:
            logger.info(f"    • {cls}")
        if len(booking_classes) > 15:
            logger.info(f"    ... and {len(booking_classes) - 15} more")
    else:
        logger.info("  (no booking-related classes found)")
    
    # Summary
    logger.info(f"\n📊 SUMMARY:")
    logger.info(f"  ✓ Success: {scraped_data.success}")
    logger.info(f"  ✓ HTML size: {len(scraped_data.html)} chars")
    if scraped_data.error:
        logger.info(f"  ✗ Error: {scraped_data.error}")
    
    logger.info("=" * 80 + "\n")


def log_detection_analysis(
    url: str,
    provider_name: str,
    detection: Dict,
    all_checked: List[str]
):
    """
    Log detailed detection analysis.
    
    Args:
        url: URL being analyzed
        provider_name: Detected provider name
        detection: Detection result dict
        all_checked: List of all providers checked
    """
    logger.info("=" * 80)
    logger.info(f"🎯 DETECTION RESULT: {url}")
    logger.info("=" * 80)
    
    if provider_name:
        logger.info(f"\n✅ DETECTED: {provider_name}")
        logger.info(f"  Method: {detection.get('method')}")
        logger.info(f"  Confidence: {detection.get('confidence', 0):.1%}")
        logger.info(f"  Matches: {detection.get('matches', [])}")
    else:
        logger.info(f"\n❌ NO ENGINE DETECTED")
    
    logger.info(f"\n📋 Providers checked: {len(all_checked)}")
    logger.info(f"  {', '.join(all_checked[:10])}")
    if len(all_checked) > 10:
        logger.info(f"  ... and {len(all_checked) - 10} more")
    
    logger.info("=" * 80 + "\n")


def compare_patterns_with_data(
    provider_name: str,
    patterns: Dict,
    scraped_data: ScrapedData
) -> Dict:
    """
    Compare provider patterns against scraped data and show matches/misses.
    
    Args:
        provider_name: Provider name
        patterns: Provider detection patterns
        scraped_data: Scraped data
    
    Returns:
        Dict with comparison results
    """
    results = {
        'provider': provider_name,
        'script_matches': [],
        'iframe_matches': [],
        'data_attr_matches': [],
        'css_matches': [],
        'total_potential_matches': 0,
    }
    
    detection_patterns = patterns.get('detection_patterns', {})
    
    # Check scripts
    script_patterns = detection_patterns.get('script_domains', [])
    for pattern in script_patterns:
        for script in scraped_data.scripts:
            if pattern.lower() in script.lower():
                results['script_matches'].append({
                    'pattern': pattern,
                    'found': script
                })
    
    # Check iframes
    iframe_patterns = detection_patterns.get('iframe_domains', [])
    for pattern in iframe_patterns:
        for iframe in scraped_data.iframes:
            if pattern.lower() in iframe.lower():
                results['iframe_matches'].append({
                    'pattern': pattern,
                    'found': iframe
                })
    
    # Check data attributes
    data_patterns = detection_patterns.get('data_attributes', [])
    for pattern in data_patterns:
        pattern_clean = pattern.lower().replace('data-', '')
        for attr_key in scraped_data.data_attributes.keys():
            if pattern_clean in attr_key:
                results['data_attr_matches'].append({
                    'pattern': pattern,
                    'found': attr_key
                })
    
    # Check CSS
    css_patterns = detection_patterns.get('css_classes', [])
    for pattern in css_patterns:
        pattern_clean = pattern.lower().replace('.', '').replace('#', '')
        for css in scraped_data.css_classes:
            if pattern_clean in css:
                results['css_matches'].append({
                    'pattern': pattern,
                    'found': css
                })
    
    results['total_potential_matches'] = (
        len(results['script_matches']) +
        len(results['iframe_matches']) +
        len(results['data_attr_matches']) +
        len(results['css_matches'])
    )
    
    return results


def log_pattern_comparison(comparison: Dict):
    """Log the pattern comparison results."""
    provider = comparison['provider']
    total = comparison['total_potential_matches']
    
    logger.info(f"\n🔬 PATTERN ANALYSIS: {provider}")
    logger.info(f"  Total potential matches: {total}")
    
    if comparison['script_matches']:
        logger.info(f"\n  📜 Script matches ({len(comparison['script_matches'])}):")
        for match in comparison['script_matches'][:5]:
            logger.info(f"    ✓ {match['pattern']} → {match['found'][:60]}")
    
    if comparison['iframe_matches']:
        logger.info(f"\n  🖼️  Iframe matches ({len(comparison['iframe_matches'])}):")
        for match in comparison['iframe_matches'][:5]:
            logger.info(f"    ✓ {match['pattern']} → {match['found'][:60]}")
    
    if comparison['data_attr_matches']:
        logger.info(f"\n  🏷️  Data attr matches ({len(comparison['data_attr_matches'])}):")
        for match in comparison['data_attr_matches'][:5]:
            logger.info(f"    ✓ {match['pattern']} → {match['found']}")
    
    if comparison['css_matches']:
        logger.info(f"\n  🎨 CSS matches ({len(comparison['css_matches'])}):")
        for match in comparison['css_matches'][:5]:
            logger.info(f"    ✓ {match['pattern']} → {match['found']}")