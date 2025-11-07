import { BookingEngine } from "@/types/booking-engine";
import patternsData from "./booking_engine_patterns.json";

/**
 * Transforms the JSON patterns data into BookingEngine format
 * Extracts real data from the comprehensive booking engine patterns file
 */
function parseBookingEngines(): BookingEngine[] {
  const providers = patternsData.providers as Record<string, any>;
  const engines: BookingEngine[] = [];

  for (const [name, data] of Object.entries(providers)) {
    const confidence = mapConfidence(data.confidence);
    
    engines.push({
      id: name.toLowerCase().replace(/\s+/g, "-"),
      name,
      scriptDomains: data.detection_patterns?.script_domains || [],
      iframeDomains: data.detection_patterns?.iframe_domains || [],
      confidence,
      enabled: true,
    });
  }

  return engines;
}

function mapConfidence(confidence: string): "Very High" | "High" | "Medium" | "Low" {
  switch (confidence) {
    case "VERY_HIGH":
      return "Very High";
    case "HIGH":
      return "High";
    case "MEDIUM":
      return "Medium";
    case "LOW":
      return "Low";
    default:
      return "Medium";
  }
}

export const bookingEngines: BookingEngine[] = parseBookingEngines();

// Export additional metadata
export const engineMetadata = {
  version: patternsData._metadata.version,
  totalProviders: patternsData._metadata.total_providers,
  created: patternsData._metadata.created,
};
