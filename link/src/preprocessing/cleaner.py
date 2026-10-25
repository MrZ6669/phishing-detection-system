"""
URL string parsing and normalization utilities.
CRITICAL CONSTRAINT: This module performs pure lexical parsing.
It MUST NEVER issue network requests, fetch remote content, or resolve DNS.
"""
import re
from urllib.parse import urlparse
from typing import Dict, Any


class UrlCleaner:
    """
    Normalizes and parses raw URL strings safely.
    """

    @classmethod
    def normalize_url(cls, raw_url: str) -> str:
        """Trims whitespace and normalizes scheme."""
        if not raw_url or not isinstance(raw_url, str):
            return ""
        cleaned = raw_url.strip()
        # If no scheme is provided, prefix with http:// for standard RFC 3986 parsing
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*://', cleaned):
            cleaned = "http://" + cleaned
        return cleaned

    @classmethod
    def parse_components(cls, url: str) -> Dict[str, str]:
        """
        Extracts structural components purely via lexical parsing.
        """
        normalized = cls.normalize_url(url)
        parsed = urlparse(normalized)
        netloc = parsed.netloc.lower()

        # Split port if present
        host = netloc.split(":")[0] if ":" in netloc else netloc

        return {
            "raw_input": url,
            "normalized_url": normalized,
            "scheme": parsed.scheme.lower(),
            "netloc": netloc,
            "host": host,
            "path": parsed.path,
            "query": parsed.query,
            "fragment": parsed.fragment,
        }
