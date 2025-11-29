"""
Claim Extractor Service
Extracts and normalizes claims from various input formats
"""

import re
from urllib.parse import urlparse

class ClaimExtractor:
    def __init__(self):
        self.url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )

    def extract_from_text(self, text):
        """
        Extract claim from plain text
        Returns cleaned text and any URLs found
        """
        urls = self.url_pattern.findall(text)
        
        # Remove URLs from text for cleaner analysis
        clean_text = self.url_pattern.sub('', text).strip()
        
        return {
            'text': clean_text,
            'urls': urls,
            'has_urls': len(urls) > 0
        }

    def extract_from_url(self, url):
        """
        Extract claim from URL
        In production, this would scrape the page content
        """
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            
            # Check if it's a trusted domain
            trusted_domains = [
                'gov.in', 'nic.in', 'education.gov.in', 
                'ugc.ac.in', 'cbse.gov.in', 'aicte-india.org'
            ]
            
            is_trusted = any(trusted in domain for trusted in trusted_domains)
            
            return {
                'url': url,
                'domain': domain,
                'is_trusted': is_trusted
            }
        except:
            return None

    def detect_language(self, text):
        """
        Simple language detection based on character sets
        In production, use langdetect or similar library
        """
        # Devanagari script (Hindi, Marathi)
        if re.search(r'[\u0900-\u097F]', text):
            return 'hi'  # Could be Hindi or Marathi
        
        # Tamil script
        if re.search(r'[\u0B80-\u0BFF]', text):
            return 'ta'
        
        # Telugu script
        if re.search(r'[\u0C00-\u0C7F]', text):
            return 'te'
        
        # Bengali script
        if re.search(r'[\u0980-\u09FF]', text):
            return 'bn'
        
        # Default to English
        return 'en'

    def normalize_claim(self, text):
        """
        Normalize claim text for better matching
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?]', '', text)
        
        return text

claim_extractor = ClaimExtractor()
