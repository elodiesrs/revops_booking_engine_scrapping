export interface BookingEngine {
  id: string;
  name: string;
  scriptDomains: string[];
  iframeDomains: string[];
  confidence: "Very High" | "High" | "Medium" | "Low";
  enabled: boolean;
}

export interface AnalysisResult {
  url: string;
  engine: string | null;
  method: "Script" | "Iframe" | "Data-attr" | null;
  confidence: number;
  status: "pending" | "processing" | "success" | "error";
  error?: string;
  processingStep?: string;
}

export type ProcessingStep = 
  | "Fetching page..." 
  | "Scanning scripts..." 
  | "Scanning iframes..." 
  | "Analyzing patterns..."
  | "Complete";
