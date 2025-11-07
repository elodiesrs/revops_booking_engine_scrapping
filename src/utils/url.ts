/**
 * URL parsing and validation utilities
 */

export function parseUrls(input: string): string[] {
  return input
    .split("\n")
    .map((u) => u.trim())
    .filter((u) => u.length > 0 && isValidUrl(u));
}

function isValidUrl(url: string): boolean {
  try {
    const urlToTest = url.startsWith('http') ? url : `https://${url}`;
    const parsedUrl = new URL(urlToTest);
    
    if (!parsedUrl.hostname || parsedUrl.hostname.length < 3) {
      return false;
    }
    
    if (!parsedUrl.hostname.includes('.')) {
      return false;
    }
    
    const domainRegex = /^[a-zA-Z0-9][a-zA-Z0-9-]{0,61}[a-zA-Z0-9]?(\.[a-zA-Z0-9][a-zA-Z0-9-]{0,61}[a-zA-Z0-9]?)*\.[a-zA-Z]{2,}$/;
    if (!domainRegex.test(parsedUrl.hostname)) {
      return false;
    }
    
    return true;
  } catch {
    return false;
  }
}

export function countValidUrls(input: string): number {
  return parseUrls(input).length;
}
