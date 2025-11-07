"""
Utility functions for loading and accessing booking engine patterns.
Loads patterns from booking_engine_patterns.json and provides caching.
"""

import json
import logging
from typing import Dict, List, Optional
from functools import lru_cache
from config import get_patterns_path

logger = logging.getLogger(__name__)


# Global cache for patterns
_patterns_cache: Optional[Dict] = None


def load_patterns() -> Dict:
    """
    Load booking engine patterns from JSON file.
    Results are cached in memory for performance.
    
    Returns:
        Dict containing full patterns structure with metadata, providers, etc.
    """
    global _patterns_cache
    
    if _patterns_cache is not None:
        return _patterns_cache
    
    try:
        patterns_path = get_patterns_path()
        logger.info(f"Loading patterns from: {patterns_path}")
        
        with open(patterns_path, 'r', encoding='utf-8') as f:
            patterns = json.load(f)
        
        # Validate structure
        if '_metadata' not in patterns:
            logger.warning("Patterns file missing _metadata section")
        
        if 'providers' not in patterns:
            raise ValueError("Patterns file must contain 'providers' section")
        
        _patterns_cache = patterns
        
        total_providers = len(patterns.get('providers', {}))
        logger.info(f"Successfully loaded {total_providers} booking engine patterns")
        
        return _patterns_cache
        
    except FileNotFoundError as e:
        logger.error(f"Patterns file not found: {e}")
        raise
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in patterns file: {e}")
        raise
    except Exception as e:
        logger.error(f"Error loading patterns: {e}")
        raise


def get_ota_exclusions() -> List[str]:
    """
    Get list of OTA domains to exclude from detection.
    
    Returns:
        List of OTA domain strings (e.g., ['booking.com', 'expedia.com'])
    """
    patterns = load_patterns()
    ota_exclusions = patterns.get('ota_exclusions', {})
    return ota_exclusions.get('domains', [])


def get_provider_patterns(provider_name: str) -> Optional[Dict]:
    """
    Get detection patterns for a specific booking engine provider.
    
    Args:
        provider_name: Name of the provider (e.g., "D-Edge", "SiteMinder")
    
    Returns:
        Dict containing provider patterns or None if not found
    """
    patterns = load_patterns()
    providers = patterns.get('providers', {})
    return providers.get(provider_name)


def get_all_providers() -> Dict[str, Dict]:
    """
    Get all provider patterns.
    
    Returns:
        Dict mapping provider names to their patterns
    """
    patterns = load_patterns()
    return patterns.get('providers', {})


def get_critical_providers() -> List[str]:
    """
    Get list of CRITICAL priority providers.
    These should be checked first during detection.
    
    Returns:
        List of provider names with CRITICAL priority
    """
    providers = get_all_providers()
    critical = []
    
    for name, data in providers.items():
        if data.get('priority') == 'CRITICAL':
            critical.append(name)
    
    logger.debug(f"Found {len(critical)} critical providers: {critical}")
    return critical


def get_high_priority_providers() -> List[str]:
    """
    Get list of HIGH priority providers.
    
    Returns:
        List of provider names with HIGH priority
    """
    providers = get_all_providers()
    high = []
    
    for name, data in providers.items():
        if data.get('priority') == 'HIGH':
            high.append(name)
    
    return high


def get_confidence_score(confidence_level: str) -> float:
    """
    Convert confidence level string to numeric score.
    
    Args:
        confidence_level: String like "VERY_HIGH", "HIGH", "MEDIUM", "LOW"
    
    Returns:
        Float between 0.0 and 1.0
    """
    confidence_map = {
        'VERY_HIGH': 0.97,  # 95-99%
        'HIGH': 0.90,       # 85-94%
        'MEDIUM': 0.77,     # 70-84%
        'LOW': 0.60,        # 50-69%
    }
    
    return confidence_map.get(confidence_level, 0.50)


@lru_cache(maxsize=1)
def get_patterns_metadata() -> Dict:
    """
    Get metadata about the patterns file.
    Cached for performance.
    
    Returns:
        Dict containing metadata (total providers, confidence levels, etc.)
    """
    patterns = load_patterns()
    return patterns.get('_metadata', {})


def reload_patterns() -> Dict:
    """
    Force reload patterns from disk, clearing cache.
    Useful for development or when patterns file is updated.
    
    Returns:
        Dict containing reloaded patterns
    """
    global _patterns_cache
    _patterns_cache = None
    get_patterns_metadata.cache_clear()
    logger.info("Patterns cache cleared, reloading...")
    return load_patterns()


def get_total_providers_count() -> int:
    """
    Get total number of providers in patterns file.
    
    Returns:
        Integer count of providers
    """
    providers = get_all_providers()
    return len(providers)

def normalize_provider_name(name: str) -> str:
    """
    Normalize provider name for matching.
    
    Args:
        name: Provider name (e.g., "D-Edge", "d-edge", "dedge")
    
    Returns:
        Normalized name
    """
    return name.lower().replace(' ', '-').replace('_', '-')


def find_provider_by_name(search_name: str) -> Optional[Dict]:
    """
    Find provider by name with fuzzy matching.
    
    Args:
        search_name: Name to search for
    
    Returns:
        Provider data or None
    """
    providers = get_all_providers()
    search_normalized = normalize_provider_name(search_name)
    
    # Exact match first
    for name, data in providers.items():
        if normalize_provider_name(name) == search_normalized:
            return data
    
    # Partial match
    for name, data in providers.items():
        name_normalized = normalize_provider_name(name)
        if search_normalized in name_normalized or name_normalized in search_normalized:
            return data
    
    return None

