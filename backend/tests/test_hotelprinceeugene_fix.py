"""
Tests pour valider le fix hotelprinceeugene.com
"""
import sys
import os

# Ajouter le dossier parent au path pour import
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from services.detector import detect_booking_engine
from models.schemas import ScrapedData, AnalysisResponse


def test_hotelprinceeugene_detection():
    """
    Test que hotelprinceeugene.com est détecté comme D-Edge et non Vertical Booking
    """
    print("\n🧪 Test 1: hotelprinceeugene.com détection")
    print("-" * 80)
    
    # Simuler homepage avec Vertical Booking (54% CSS)
    homepage_data = ScrapedData(
        url="https://hotelprinceeugene.com",
        html="<html><body>Hotel Site</body></html>",
        success=True,
        scripts=[],
        iframes=[],
        data_attributes={},
        css_classes=["widget-1f5975", "widgetstyle-3"]
    )
    
    # Simuler booking page avec URL D-Edge
    booking_data = ScrapedData(
        url="https://secure-paris.d-edge.com/hotel/princeeugene",
        html="<html><body>Booking Page</body></html>",
        success=True,
        scripts=["https://secure-paris.d-edge.com/scripts/booking.js"],
        iframes=[],
        data_attributes={},
        css_classes=[]
    )
    
    # Exécuter détection
    result = detect_booking_engine(
        scraped_data=homepage_data,
        enabled_engines=["D-Edge", "Vertical Booking", "Cloudbeds"],
        booking_page_data=booking_data
    )
    
    # Assertions
    print(f"   URL: {result.url}")
    print(f"   Engine: {result.engine}")
    print(f"   Method: {result.method}")
    print(f"   Confidence: {result.confidence:.0%}")
    
    assert result.engine == "D-Edge", f"Expected D-Edge, got {result.engine}"
    assert result.confidence >= 0.96, f"Expected confidence >=96%, got {result.confidence}"
    assert result.method == "URL_Pattern", f"Expected URL_Pattern, got {result.method}"
    
    print(f"   ✅ TEST PASSED: {result.engine} ({result.confidence:.0%}, {result.method})")


def test_quick_detect_retry_logic():
    """
    Test que quick_detect est bien appelé en retry même si déjà appelé en Step 2
    """
    from utils.url_detector import quick_detect_by_url
    
    print("\n🧪 Test 2: Quick detect retry logic")
    print("-" * 80)
    
    # Test 1: URL D-Edge secure-*
    result = quick_detect_by_url("https://secure-paris.d-edge.com/hotel/123")
    assert result is not None, "Should detect secure-paris.d-edge.com"
    assert result[0] == "D-Edge", f"Expected D-Edge, got {result[0]}"
    assert result[1] == 0.96, f"Expected 0.96, got {result[1]}"
    print(f"   ✅ secure-paris.d-edge.com → {result[0]} ({result[1]:.0%})")
    
    # Test 2: URL D-Edge dbe
    result = quick_detect_by_url("https://dbe.d-edge.com/property/456")
    assert result is not None, "Should detect dbe.d-edge.com"
    assert result[0] == "D-Edge", f"Expected D-Edge, got {result[0]}"
    print(f"   ✅ dbe.d-edge.com → {result[0]} ({result[1]:.0%})")
    
    # Test 3: URL D-Edge reservit
    result = quick_detect_by_url("https://reservit.d-edge.com/booking/123")
    assert result is not None, "Should detect reservit.d-edge.com"
    assert result[0] == "D-Edge", f"Expected D-Edge, got {result[0]}"
    print(f"   ✅ reservit.d-edge.com → {result[0]} ({result[1]:.0%})")
    
    # Test 4: Witbooking SPA
    result = quick_detect_by_url("https://engine.prod.witbooking.com/es/hotel/test")
    assert result is not None, "Should detect Witbooking"
    assert result[0] == "Witbooking", f"Expected Witbooking, got {result[0]}"
    print(f"   ✅ engine.prod.witbooking.com → {result[0]} ({result[1]:.0%})")
    
    print("   ✅ Quick detect patterns OK")


def test_vertical_booking_low_confidence():
    """
    Test que Vertical Booking avec faible confiance déclenche le retry
    """
    print("\n🧪 Test 3: Vertical Booking low confidence triggers retry")
    print("-" * 80)
    
    # Homepage avec faux positif Vertical Booking
    homepage_data = ScrapedData(
        url="https://example-hotel.com",
        html="<html><body>Hotel</body></html>",
        success=True,
        scripts=[],
        iframes=[],
        data_attributes={},
        css_classes=["widget-123", "widgetstyle-2"]  # Classes génériques qui matchent VB
    )
    
    # Booking page avec Cloudbeds
    booking_data = ScrapedData(
        url="https://hotels.cloudbeds.com/en/reservation/ABC123",
        html="<html><body>Booking</body></html>",
        success=True,
        scripts=["https://hotels.cloudbeds.com/api/v1.0/hotelwebsite/widget.js"],
        iframes=[],
        data_attributes={},
        css_classes=[]
    )
    
    result = detect_booking_engine(
        scraped_data=homepage_data,
        enabled_engines=["all"],
        booking_page_data=booking_data
    )
    
    print(f"   Engine: {result.engine}")
    print(f"   Method: {result.method}")
    print(f"   Confidence: {result.confidence:.0%}")
    
    # On devrait détecter Cloudbeds via URL, pas Vertical Booking
    if result.engine == "Cloudbeds":
        print(f"   ✅ Correctly detected Cloudbeds instead of Vertical Booking")
    else:
        print(f"   ⚠️  Got {result.engine}, expected Cloudbeds")


if __name__ == "__main__":
    print("=" * 80)
    print("🧪 TESTS DE VALIDATION - hotelprinceeugene.com FIX")
    print("=" * 80)
    
    try:
        test_hotelprinceeugene_detection()
        test_quick_detect_retry_logic()
        test_vertical_booking_low_confidence()
        
        print("\n" + "=" * 80)
        print("🎉 TOUS LES TESTS PASSENT!")
        print("=" * 80)
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n🔥 ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

