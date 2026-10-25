"""
Email text cleaning and preprocessing utilities.
"""
import re
import html
from typing import List, Tuple
from bs4 import BeautifulSoup


class EmailCleaner:
    """
    Standardized email cleaner for HTML stripping, text normalization,
    and URL extraction without visiting external links.
    """

    URL_REGEX = re.compile(
        r'https?://[^\s<>"\'\)]+|www\.[^\s<>"\'\)]+',
        re.IGNORECASE
    )

    @classmethod
    def clean_html(cls, raw_html: str) -> str:
        """Strips HTML tags safely and decodes HTML entities."""
        if not raw_html or not isinstance(raw_html, str):
            return ""
        # Unescape HTML entities
        unescaped = html.unescape(raw_html)
        # Parse using BeautifulSoup to extract clean visible text
        soup = BeautifulSoup(unescaped, "html.parser")
        # Remove script and style elements
        for element in soup(["script", "style", "noscript"]):
            element.decompose()
        text = soup.get_text(separator=" ")
        return cls.normalize_whitespace(text)

    @classmethod
    def normalize_whitespace(cls, text: str) -> str:
        """Collapses multiple spaces and linebreaks into clean single spaces."""
        if not text:
            return ""
        return re.sub(r'\s+', ' ', text).strip()

    @classmethod
    def extract_urls(cls, text: str) -> List[str]:
        """Extracts all URLs present in email subject or body."""
        if not text:
            return []
        matches = cls.URL_REGEX.findall(text)
        cleaned = [m.rstrip(".,;:?'\")") for m in matches if m.rstrip(".,;:?'\")")]
        return list(dict.fromkeys(cleaned))  # preserve order, remove duplicates

    @classmethod
    def clean_email(cls, subject: str = "", body: str = "", sender: str = "") -> dict:
        """
        Complete cleaning pipeline for an incoming email record.
        """
        clean_subject = cls.normalize_whitespace(cls.clean_html(subject or ""))
        clean_body = cls.normalize_whitespace(cls.clean_html(body or ""))
        clean_sender = cls.normalize_whitespace(sender or "").lower()

        extracted_urls = cls.extract_urls(f"{subject} {body}")

        combined_text = f"{clean_subject} {clean_body}".strip()

        return {
            "sender": clean_sender,
            "subject": clean_subject,
            "body": clean_body,
            "combined_text": combined_text,
            "urls": extracted_urls,
            "url_count": len(extracted_urls),
        }
