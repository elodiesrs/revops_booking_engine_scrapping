/**
 * API Configuration
 * Handles environment-specific API URLs
 */

export const API_CONFIG = {
  // Backend API URL
  baseUrl: import.meta.env.VITE_API_URL || "http://localhost:8000",
  
  // WebSocket URL (derived from baseUrl if not specified)
  wsUrl: import.meta.env.VITE_WS_URL || import.meta.env.VITE_API_URL?.replace("http", "ws") || "ws://localhost:8000",
  
  // Request timeouts
  timeout: 30000, // 30 seconds
  
  // Retry configuration
  maxRetries: 3,
  retryDelay: 1000,
  
  // Mock mode
  useMock: import.meta.env.VITE_USE_MOCK_API === 'true',
} as const;

/**
 * Get the full API URL for an endpoint
 */
export function getApiUrl(endpoint: string): string {
  const base = API_CONFIG.baseUrl.replace(/\/$/, ''); // Remove trailing slash
  const path = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  return `${base}${path}`;
}

/**
 * Get the WebSocket URL for an endpoint
 */
export function getWsUrl(endpoint: string): string {
  const base = API_CONFIG.wsUrl.replace(/\/$/, ''); // Remove trailing slash
  const path = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
  return `${base}${path}`;
}

/**
 * Check if running in production
 */
export function isProduction(): boolean {
  return import.meta.env.PROD;
}

/**
 * Check if running in development
 */
export function isDevelopment(): boolean {
  return import.meta.env.DEV;
}

