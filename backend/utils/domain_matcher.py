"""
Advanced domain matching utilities for booking engine detection.
Provides intelligent domain comparison and normalization.
"""

import re
from typing import List, Set, Tuple
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)


class DomainMatcher:
    """
    Intelligent domain matcher with support for:
    - Subdomain matching (websdk.d-edge.com matches d-edge.com)
    - Protocol normalization
    - www. removal
    - Fuzzy matching with scoring
    """
    
    def __init__(self):
        # Pre-compiled regex patterns for performance
        self._domain_regex = re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9-]*\.[a-zA-Z]{2,}$')
        self._protocol_regex = re.compile(r'^https?://')
        
    def normalize_domain(self, domain_or_url: str) -> str:
        """
        Normalize a domain or URL to just the domain part.
        
        Examples:
            https://www.d-edge.com/path -> d-edge.com
            //cdn.example.com -> example.com
            www.booking.com -> booking.com
        
        Args:
            domain_or_url: Input string (domain or URL)
        
        Returns:
            Normalized domain string (lowercase, no protocol, no www)
        """
        if not domain_or_url:
            return ""
        
        domain = domain_or_url.lower().strip()
        
        # Remove protocol
        domain = self._protocol_regex.sub('', domain)
        domain = domain.replace('//', '')
        
        # Parse URL if it looks like one
        if '/' in domain:
            try:
                parsed = urlparse('http://' + domain)
                domain = parsed.netloc or domain.split('/')[0]
            except:
                domain = domain.split('/')[0]
        
        # Remove www prefix
        if domain.startswith('www.'):
            domain = domain[4:]
        
        # Remove port if present
        if ':' in domain:
            domain = domain.split(':')[0]
        
        return domain
    
    def get_base_domain(self, domain: str) -> str:
        """
        Extract base domain (last 2 parts).
        
        Examples:
            websdk.d-edge.com -> d-edge.com
            api.booking.example.com -> example.com
            cdn.cloudflare.net -> cloudflare.net
        
        Args:
            domain: Domain string
        
        Returns:
            Base domain (last 2 parts)
        """
        normalized = self.normalize_domain(domain)
        parts = normalized.split('.')
        
        # Handle special cases (co.uk, com.au, etc.)
        if len(parts) >= 3 and parts[-2] in ['co', 'com', 'net', 'org', 'gov']:
            return '.'.join(parts[-3:])
        
        # Standard case: return last 2 parts
        if len(parts) >= 2:
            return '.'.join(parts[-2:])
        
        return normalized
    
    def get_all_domain_variants(self, domain: str) -> Set[str]:
        """
        Get all variants of a domain for matching.
        
        Examples:
            websdk.d-edge.com -> {
                'websdk.d-edge.com',
                'd-edge.com',
                'edge.com'
            }
        
        Args:
            domain: Input domain
        
        Returns:
            Set of domain variants
        """
        variants = set()
        normalized = self.normalize_domain(domain)
        
        if not normalized:
            return variants
        
        # Add normalized full domain
        variants.add(normalized)
        
        # Add base domain
        base = self.get_base_domain(normalized)
        if base != normalized:
            variants.add(base)
        
        # Add all subdomain variations
        parts = normalized.split('.')
        for i in range(len(parts) - 1):
            variant = '.'.join(parts[i:])
            if variant and len(variant.split('.')) >= 2:
                variants.add(variant)
        
        return variants
    
    def matches_pattern(
        self,
        pattern: str,
        candidates: List[str],
        method: str = "smart"
    ) -> Tuple[bool, float, str]:
        """
        Check if pattern matches any candidate with scoring.
        
        Args:
            pattern: Pattern to search for (e.g., "d-edge.com")
            candidates: List of candidate strings (URLs, domains)
            method: Matching method ("exact", "base", "subdomain", "smart")
        
        Returns:
            Tuple of (matched: bool, confidence: float, matched_value: str)
        """
        if not pattern or not candidates:
            return (False, 0.0, "")
        
        pattern_normalized = self.normalize_domain(pattern)
        pattern_base = self.get_base_domain(pattern)
        
        best_match = ""
        best_confidence = 0.0
        
        for candidate in candidates:
            candidate_normalized = self.normalize_domain(candidate)
            
            # Skip empty
            if not candidate_normalized:
                continue
            
            # Method 1: Exact match (highest confidence)
            if pattern_normalized == candidate_normalized:
                return (True, 0.99, candidate)
            
            # Method 2: Base domain match (high confidence)
            candidate_base = self.get_base_domain(candidate_normalized)
            if pattern_base == candidate_base:
                confidence = 0.95 if pattern_normalized in candidate_normalized else 0.90
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_match = candidate
            
            # Method 3: Pattern in candidate (medium confidence)
            elif pattern_normalized in candidate_normalized:
                confidence = 0.85
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_match = candidate
            
            # Method 4: Candidate in pattern (lower confidence)
            elif candidate_normalized in pattern_normalized:
                confidence = 0.75
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_match = candidate
        
        if best_match:
            return (True, best_confidence, best_match)
        
        return (False, 0.0, "")
    
    def extract_domains_from_urls(self, urls: List[str]) -> Set[str]:
        """
        Extract all unique normalized domains from a list of URLs.
        Includes both full domains and base domains.
        
        Args:
            urls: List of URLs or domains
        
        Returns:
            Set of unique normalized domains
        """
        domains = set()
        
        for url in urls:
            try:
                # Get all variants
                variants = self.get_all_domain_variants(url)
                domains.update(variants)
            except Exception as e:
                logger.debug(f"Error extracting domain from {url}: {e}")
                continue
        
        return domains


# Global singleton instance
_domain_matcher = DomainMatcher()


def get_domain_matcher() -> DomainMatcher:
    """Get the global DomainMatcher instance."""
    return _domain_matcher


# Convenience functions
def normalize_domain(domain: str) -> str:
    """Normalize a domain (convenience function)."""
    return _domain_matcher.normalize_domain(domain)


def matches_pattern(pattern: str, candidates: List[str]) -> Tuple[bool, float, str]:
    """Check if pattern matches candidates (convenience function)."""
    return _domain_matcher.matches_pattern(pattern, candidates)


def get_base_domain(domain: str) -> str:
    """Get base domain (convenience function)."""
    return _domain_matcher.get_base_domain(domain)