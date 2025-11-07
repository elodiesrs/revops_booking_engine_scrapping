"""
Core services for scraping and detection.
"""

from .scraper import scrape_url
from .detector import detect_booking_engine

__all__ = ["scrape_url", "detect_booking_engine"]

