/**
 * API service for booking engine analysis
 * 
 * This file provides mock implementation for development.
 * Replace with actual API calls when backend is ready.
 */

export interface AnalysisRequest {
  urls: string[];
  enabledEngines: string[];
}

export interface AnalysisResponse {
  url: string;
  engine: string | null;
  method: "Script" | "Iframe" | "Data-attr" | null;
  confidence: number;
  propertyId?: string;
}

export interface AnalysisProgress {
  url: string;
  status: "pending" | "analyzing" | "completed" | "error";
  result?: AnalysisResponse;
  error?: string;
}

export class ApiError extends Error {
  constructor(
    message: string,
    public statusCode?: number,
    public retryable: boolean = false
  ) {
    super(message);
    this.name = "ApiError";
  }
}

const API_CONFIG = {
  baseUrl: import.meta.env.VITE_API_URL || "http://localhost:8000",
  timeout: 30000,
  maxRetries: 3,
  retryDelay: 1000,
};

/**
 * Analyze URLs via API backend
 */
export async function analyzeUrls(
  request: AnalysisRequest,
  onProgress?: (progress: AnalysisProgress[]) => void
): Promise<AnalysisResponse[]> {
  const USE_MOCK = import.meta.env.VITE_USE_MOCK_API === 'true';
  
  if (USE_MOCK) {
    console.log('[API] Using MOCK data');
    return analyzeMock(request, onProgress);
  }
  
  // Use WebSocket for real-time updates
  console.log('[API] Using REAL backend via WebSocket');
  return analyzeUrlsRealtime(request, onProgress || (() => {}));
}

/**
 * Analyze with WebSocket for real-time updates
 */
export async function analyzeUrlsRealtime(
  request: AnalysisRequest,
  onProgress: (progress: AnalysisProgress[]) => void
): Promise<AnalysisResponse[]> {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(`${API_CONFIG.baseUrl.replace('http', 'ws')}/ws/analyze`);
    const results: AnalysisResponse[] = [];
    const progressMap = new Map<string, AnalysisProgress>();

    const timeout = setTimeout(() => {
      ws.close();
      reject(new ApiError("Analysis timeout", undefined, true));
    }, API_CONFIG.timeout * request.urls.length);

    ws.onopen = () => {
      console.log("[WebSocket] Connected to analysis service");
      ws.send(JSON.stringify(request));
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        if (data.type === "progress") {
          const progress = data.data as AnalysisProgress;
          progressMap.set(progress.url, progress);
          onProgress(Array.from(progressMap.values()));

          if (progress.status === "completed" && progress.result) {
            results.push(progress.result);
          }
        } else if (data.type === "complete") {
          clearTimeout(timeout);
          ws.close();
          resolve(results);
        } else if (data.type === "error") {
          clearTimeout(timeout);
          ws.close();
          reject(new ApiError(data.message, undefined, false));
        }
      } catch (error) {
        console.error("[WebSocket] Parse error:", error);
      }
    };

    ws.onerror = (error) => {
      console.error("[WebSocket] Error:", error);
      clearTimeout(timeout);
      reject(new ApiError("WebSocket connection failed", undefined, true));
    };

    ws.onclose = (event) => {
      console.log("[WebSocket] Disconnected:", event.code, event.reason);
      clearTimeout(timeout);
      if (!event.wasClean) {
        reject(new ApiError("WebSocket connection closed unexpectedly", undefined, true));
      }
    };
  });
}

/**
 * Fetch with automatic retry and timeout
 */
async function fetchWithRetry(
  url: string,
  options: RequestInit,
  retries = API_CONFIG.maxRetries
): Promise<Response> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.timeout);

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    if ((response.status >= 500 || response.status === 429) && retries > 0) {
      console.warn(`[API] Retry ${API_CONFIG.maxRetries - retries + 1}/${API_CONFIG.maxRetries}`);
      await delay(API_CONFIG.retryDelay);
      return fetchWithRetry(url, options, retries - 1);
    }

    return response;
  } catch (error) {
    clearTimeout(timeoutId);

    if (error instanceof Error && error.name === "AbortError") {
      throw new ApiError("Request timeout", 408, true);
    }

    if (retries > 0) {
      console.warn(`[API] Retry ${API_CONFIG.maxRetries - retries + 1}/${API_CONFIG.maxRetries}`);
      await delay(API_CONFIG.retryDelay);
      return fetchWithRetry(url, options, retries - 1);
    }

    throw error;
  }
}

/**
 * Mock implementation for development
 */
async function analyzeMock(
  request: AnalysisRequest,
  onProgress?: (progress: AnalysisProgress[]) => void
): Promise<AnalysisResponse[]> {
  const results: AnalysisResponse[] = [];
  const progressMap = new Map<string, AnalysisProgress>();

  for (const url of request.urls) {
    progressMap.set(url, {
      url,
      status: "pending",
    });
    onProgress?.(Array.from(progressMap.values()));

    await delay(300);

    progressMap.set(url, {
      url,
      status: "analyzing",
    });
    onProgress?.(Array.from(progressMap.values()));

    await delay(1500);

    const enabledEngines = request.enabledEngines;
    const hasEngine = Math.random() > 0.3;
    const result: AnalysisResponse = hasEngine
      ? {
          url,
          engine: enabledEngines[Math.floor(Math.random() * enabledEngines.length)],
          method: ["Script", "Iframe", "Data-attr"][Math.floor(Math.random() * 3)] as any,
          confidence: Math.random() * 0.3 + 0.7,
          propertyId: Math.random().toString(36).substring(7),
        }
      : {
          url,
          engine: null,
          method: null,
          confidence: 0,
        };

    results.push(result);
    progressMap.set(url, {
      url,
      status: "completed",
      result,
    });
    onProgress?.(Array.from(progressMap.values()));
  }

  return results;
}

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}
