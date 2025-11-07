"""
Booking URL Finder - Détecte les URLs de pages de réservation
Identifie intelligemment les CTAs et URLs de booking pour le scraping 2-pass
"""

import re
import logging
from typing import List, Optional, Set
from bs4 import BeautifulSoup, Tag
from urllib.parse import urljoin, urlparse

logger = logging.getLogger(__name__)


# Domaines à exclure (réseaux sociaux, analytics, etc.)
EXCLUDED_DOMAINS = {
    # Réseaux sociaux
    'facebook.com',
    'www.facebook.com',
    'fb.com',
    'instagram.com',
    'www.instagram.com',
    'twitter.com',
    'x.com',
    'linkedin.com',
    'www.linkedin.com',
    'youtube.com',
    'www.youtube.com',
    'tiktok.com',
    'www.tiktok.com',
    'pinterest.com',
    'www.pinterest.com',
    'tripadvisor.com',
    'www.tripadvisor.com',
    'tripadvisor.fr',
    'tripadvisor.de',
    'tripadvisor.es',
    'tripadvisor.it',
    
    # Analytics & Marketing
    'google.com',
    'google-analytics.com',
    'googletagmanager.com',
    'doubleclick.net',
    
    # Autres
    'linktr.ee',  # Agrégateur de liens
    'maps.google.com',
}

# Domaines de moteurs de réservation connus (ULTRA PRIORITÉ)
KNOWN_BOOKING_ENGINES = {
    'cloudbeds.com',
    'wubook.net',
    'siteminder.com',
    'd-edge.com',
    'dedge.com',
    'guestline.net',
    'roomcloud.net',
    'cubilis.com',
    'mirai.com',
    'bookassist.com',
    'omnibees.com',
    'littlehotelier.com',
    'hotelrunner.com',
    'mews.com',
    'hotelab.com',
    'hotetec.com',
    'availpro.com',
    'vertical-booking.com',
    'synxis.com',
    'fastbooking.com',
    'idiso.com',
    'witbooking.com',
    'reconline.com',
    'staah.com',
    'rezlynx.com',
    'guesty.com',
    'guestcentric.net',
    'guestcentric.com',
    'bookingmood.com',
    'ratetiger.com',
    'eviivo.com',
    'myhotelshop.com',
    'resavenues.com',
    'profitroom.com',
    'profitroom.pl',
    'seekda.com',
    'fornova.com',
    'travelclick.com',
    'travelclick.net',
    'sabre.com',
}


# Patterns de CTA (boutons) de réservation
BOOKING_CTA_PATTERNS = [
    # Français
    r'r[ée]serv',
    r'book',
    r'disponibilit[ée]',
    # Anglais
    r'book\s*(now|online|direct)',
    r'reserve',
    r'check\s*availability',
    r'make\s*a\s*reservation',
    # Allemand
    r'buchen',
    r'reservierung',
    # Espagnol
    r'reservar',
    r'reserva',
    # Italien
    r'prenota',
]

# Patterns d'URLs de réservation
BOOKING_URL_PATTERNS = [
    r'/book',
    r'/booking',
    r'/reservation',
    r'/reserve',
    r'/availability',
    r'/buchen',
    r'/reservierung',
    r'/reservar',
    r'/prenota',
    r'/resa',
    r'/reserver',
]


def is_excluded_domain(url: str) -> bool:
    """
    Vérifie si une URL appartient à un domaine exclu.
    
    Args:
        url: URL à vérifier
    
    Returns:
        True si le domaine est exclu
    """
    try:
        parsed = urlparse(url.lower())
        domain = parsed.netloc
        
        # Nettoyer le domaine (enlever www.)
        domain_clean = domain.replace('www.', '')
        
        # Vérifier si le domaine ou sous-domaine est exclu
        for excluded in EXCLUDED_DOMAINS:
            if domain_clean == excluded or domain_clean.endswith('.' + excluded):
                return True
        
        return False
    except:
        return False


def get_url_priority(url: str, base_domain: str) -> int:
    """
    Retourne la priorité d'une URL (plus élevé = plus prioritaire).
    
    Priorités :
    - 3: Moteur de réservation connu (externe)
    - 2: URL externe non blacklistée
    - 1: URL interne
    - 0: URL exclue
    
    Args:
        url: URL à évaluer
        base_domain: Domaine de base du site
    
    Returns:
        Niveau de priorité (0-3)
    """
    if is_excluded_domain(url):
        return 0
    
    try:
        parsed = urlparse(url.lower())
        url_domain = parsed.netloc.replace('www.', '')
        base_domain_clean = base_domain.replace('www.', '')
        
        # Check si c'est un moteur de réservation connu
        for engine_domain in KNOWN_BOOKING_ENGINES:
            if url_domain == engine_domain or url_domain.endswith('.' + engine_domain):
                return 3  # ULTRA PRIORITÉ
        
        # Check si c'est externe
        if url_domain != base_domain_clean:
            return 2  # PRIORITÉ HAUTE
        
        # URL interne
        return 1
    except:
        return 0


def find_booking_urls(soup: BeautifulSoup, base_url: str) -> List[str]:
    """
    Trouve les URLs potentielles de pages de réservation.
    
    Stratégie :
    1. Cherche les boutons/liens avec texte de réservation
    2. Cherche les URLs contenant des mots-clés de réservation
    3. Priorise les URLs externes (moteurs tiers)
    
    Args:
        soup: BeautifulSoup object du HTML
        base_url: URL de base pour résoudre les URLs relatives
    
    Returns:
        Liste d'URLs de pages de booking (dédupliquées et triées par priorité)
    """
    logger.info(f"🔍 Recherche d'URLs de réservation pour {base_url}")
    
    booking_urls: Set[str] = set()
    base_domain = urlparse(base_url).netloc
    
    # 1. Chercher les liens avec texte de réservation (CTA)
    all_links = soup.find_all('a', href=True)
    logger.debug(f"Analyse de {len(all_links)} liens")
    
    for link in all_links:
        href = link.get('href', '').strip()
        if not href or href.startswith('#') or href.startswith('javascript:'):
            continue
        
        # Résoudre URL relative
        absolute_url = urljoin(base_url, href)
        
        # Vérifier le texte du lien
        link_text = link.get_text().strip().lower()
        link_title = link.get('title', '').lower()
        link_class = ' '.join(link.get('class', [])).lower()
        link_id = link.get('id', '').lower()
        
        combined_text = f"{link_text} {link_title} {link_class} {link_id}"
        
        # Check si c'est un CTA de réservation
        is_booking_cta = any(
            re.search(pattern, combined_text, re.IGNORECASE)
            for pattern in BOOKING_CTA_PATTERNS
        )
        
        # Check si l'URL contient des mots-clés de réservation
        is_booking_url = any(
            re.search(pattern, absolute_url, re.IGNORECASE)
            for pattern in BOOKING_URL_PATTERNS
        )
        
        if is_booking_cta or is_booking_url:
            # NOUVEAU : Vérifier si le domaine est exclu
            if is_excluded_domain(absolute_url):
                logger.debug(f"  ⏭️  URL exclue (réseau social): {absolute_url}")
                continue
            
            # Prioriser les URLs externes (moteurs tiers)
            url_domain = urlparse(absolute_url).netloc
            if url_domain and url_domain != base_domain:
                logger.info(f"  ✅ URL externe trouvée: {absolute_url} (texte: {link_text[:50]})")
                booking_urls.add(absolute_url)
            elif is_booking_cta or is_booking_url:
                logger.info(f"  ✅ URL interne trouvée: {absolute_url} (texte: {link_text[:50]})")
                booking_urls.add(absolute_url)
    
    # 2. Chercher dans les boutons sans <a> (formulaires, JS onclick)
    buttons = soup.find_all(['button', 'input'], type=['button', 'submit'])
    for button in buttons:
        button_text = button.get_text().strip().lower()
        button_value = button.get('value', '').lower()
        button_onclick = button.get('onclick', '').lower()
        
        combined = f"{button_text} {button_value} {button_onclick}"
        
        if any(re.search(p, combined, re.IGNORECASE) for p in BOOKING_CTA_PATTERNS):
            # Extraire URL du onclick si présent
            url_match = re.search(r'(?:window\.location|href)\s*=\s*[\'"]([^\'"]+)', button_onclick)
            if url_match:
                url = urljoin(base_url, url_match.group(1))
                logger.info(f"  ✅ URL trouvée via bouton: {url}")
                booking_urls.add(url)
    
    # Trier par priorité (moteurs connus d'abord, puis externes, puis internes)
    sorted_urls = sorted(
        booking_urls,
        key=lambda url: get_url_priority(url, base_domain),
        reverse=True  # Plus haute priorité d'abord
    )
    
    logger.info(f"📊 {len(sorted_urls)} URL(s) de réservation trouvée(s)")
    
    # Log des URLs par priorité (si debug)
    if sorted_urls:
        for url in sorted_urls[:5]:  # Montrer les 5 premières
            priority = get_url_priority(url, base_domain)
            priority_label = {3: "MOTEUR", 2: "EXTERNE", 1: "INTERNE", 0: "EXCLUE"}
            logger.debug(f"  Priority {priority} ({priority_label.get(priority, '?')}): {url[:80]}")
    
    return sorted_urls


def is_likely_booking_page(url: str) -> bool:
    """
    Vérifie si une URL semble être une page de réservation.
    
    Args:
        url: URL à vérifier
    
    Returns:
        True si l'URL contient des indicateurs de page de booking
    """
    url_lower = url.lower()
    
    return any(
        re.search(pattern, url_lower)
        for pattern in BOOKING_URL_PATTERNS
    )

