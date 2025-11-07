"""
URL-based Booking Engine Detection - Ultra-fast detection for SPAs
Résout le problème des Single Page Applications (Witbooking, Cloudbeds SPA)
qui chargent leur contenu en JavaScript après le scraping HTML initial.
"""

import re
import logging
from typing import Optional, Tuple, Dict
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

# URL patterns pour détection rapide (sans scraping HTML)
# Format: provider_name -> (pattern, confidence)
URL_PATTERNS: Dict[str, Tuple[str, float]] = {
    # D-Edge - CRITICAL (tous les patterns possibles)
    "D-Edge": (
        r"(secure-[\w-]+\.d-edge\.com|dbe\.d-edge\.com|(be|cedge)\.d-edge\.com|reservit\.d-edge\.com|[\w-]+\.d-edge\.com/hotel)",
        0.96
    ),
    
    # Cloudbeds - CRITICAL
    "Cloudbeds": (
        r"[\w-]+\.cloudbeds\.com/(en/)?reservation/[\w-]+",
        0.96
    ),
    
    # Witbooking - HIGH (SPA problématique)
    "Witbooking": (
        r"engine\.(prod\.)?witbooking\.com",
        0.96
    ),
    
    # RoomCloud - HIGH
    "RoomCloud": (
        r"booking\.roomcloud\.net/be/",
        0.96
    ),
    
    # Wubook - HIGH
    "Wubook": (
        r"wubook\.net/nneb/bk",
        0.96
    ),
    
    # SiteMinder - CRITICAL
    "SiteMinder": (
        r"widget\.siteminder\.com/ibe",
        0.96
    ),
    
    # Vertical Booking - MEDIUM
    "Vertical Booking": (
        r"secure-[\w-]+\.vertical-booking\.com",
        0.96
    ),
    
    # Sabre/Synxis - HIGH
    "Sabre": (
        r"(be\.synxis\.com|synxis\.com.*signin)",
        0.89
    ),
    
    # Guestline - HIGH
    "Guestline": (
        r"(gxp\.guestline\.net|ibe\.guestline\.net)",
        0.89
    ),
    
    # Guesty - HIGH
    "Guesty": (
        r"booking\.guesty\.com",
        0.89
    ),
    
    # Cubilis - HIGH
    "Cubilis": (
        r"book\.cubilis\.com",
        0.89
    ),
}


def quick_detect_by_url(
    url: str,
    min_confidence: float = 0.85
) -> Optional[Tuple[str, float]]:
    """
    Détection ultra-rapide par analyse d'URL.
    
    Avantages:
    - Résout le problème des SPAs (Witbooking, Cloudbeds)
    - Pas de scraping HTML nécessaire
    - Détection instantanée
    - Haute confiance (96%+)
    
    Args:
        url: URL à analyser (typiquement booking_page_data.url)
        min_confidence: Seuil minimum de confiance (défaut: 0.85)
    
    Returns:
        Tuple (provider_name, confidence) ou None si aucun match
    
    Examples:
        >>> quick_detect_by_url("https://secure-paris.d-edge.com/hotel/123")
        ("D-Edge", 0.96)
        
        >>> quick_detect_by_url("https://engine.prod.witbooking.com/es/hotel/test")
        ("Witbooking", 0.96)
        
        >>> quick_detect_by_url("https://example.com/booking")
        None
    """
    try:
        # Normaliser l'URL
        url_lower = url.lower().strip()
        
        # Extraire le domaine et le path
        parsed = urlparse(url_lower)
        domain_path = f"{parsed.netloc}{parsed.path}"
        
        # Tester chaque pattern
        for provider_name, (pattern, confidence) in URL_PATTERNS.items():
            if confidence < min_confidence:
                continue
            
            # Compiler et tester le pattern
            compiled = re.compile(pattern, re.IGNORECASE)
            if compiled.search(domain_path):
                logger.info(
                    f"🚀 Quick URL detection: {provider_name} "
                    f"({confidence:.0%}) via pattern: {pattern[:50]}..."
                )
                return (provider_name, confidence)
        
        return None
    
    except Exception as e:
        logger.warning(f"Error in quick_detect_by_url: {e}")
        return None


def matches_provider_url(url: str, provider_name: str) -> bool:
    """
    Vérifie si une URL correspond à un provider spécifique.
    
    Args:
        url: URL à tester
        provider_name: Nom du provider (ex: "D-Edge", "Cloudbeds")
    
    Returns:
        True si l'URL correspond au provider
    """
    if provider_name not in URL_PATTERNS:
        return False
    
    pattern, _ = URL_PATTERNS[provider_name]
    url_lower = url.lower()
    
    try:
        compiled = re.compile(pattern, re.IGNORECASE)
        return bool(compiled.search(url_lower))
    except:
        return False


def get_supported_providers() -> list[str]:
    """
    Retourne la liste des providers supportés par la détection URL.
    
    Returns:
        Liste des noms de providers
    """
    return list(URL_PATTERNS.keys())


def get_provider_confidence(provider_name: str) -> Optional[float]:
    """
    Retourne la confiance associée à un provider.
    
    Args:
        provider_name: Nom du provider
    
    Returns:
        Niveau de confiance ou None si provider inconnu
    """
    if provider_name in URL_PATTERNS:
        _, confidence = URL_PATTERNS[provider_name]
        return confidence
    return None

