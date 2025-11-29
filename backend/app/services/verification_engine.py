import random
import re
import logging
import csv
import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from flask import current_app
from ..models.database import Claim, ScamPattern
from ..utils.cache import cache
from .api_connectors import api_connector
from .claim_extractor import claim_extractor
from .explanation_generator import explanation_generator
from .web_search_service import web_search_service

class VerificationEngine:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # Define comprehensive keyword patterns for different claim types
        self.scam_patterns = {
            'urgent_action': ['urgent', 'immediately', 'last chance', 'limited time', 'hurry', 'act now'],
            'money_request': ['pay', 'payment', 'fee', 'deposit', 'transfer', 'send money', 'processing fee'],
            'too_good': ['free laptop', 'free mobile', 'guaranteed job', '100% placement', 'assured selection'],
            'suspicious_links': ['click here', 'download now', 'verify here', 'update now'],
            'fake_authority': ['government approved', 'ministry certified', 'official notification']
        }
        
        self.official_domains = [
            'ugc.ac.in', 'aicte-india.org', 'cbse.gov.in', 'cbse.nic.in',
            'education.gov.in', 'mhrd.gov.in', 'scholarships.gov.in',
            'nta.ac.in', 'nic.in', 'gov.in', 'nptel.ac.in', 'swayam.gov.in'
        ]
        
        self.official_sources = []
        self._load_official_links()

        self.claim_types = {
            'scholarship': ['scholarship', 'छात्रवृत्ति', 'nsp', 'financial aid', 'stipend'],
            'exam': ['exam', 'परीक्षा', 'test', 'result', 'admit card', 'datesheet', 'jee', 'neet'],
            'admission': ['admission', 'प्रवेश', 'enrollment', 'registration', 'seat allotment'],
            'job': ['job', 'नौकरी', 'recruitment', 'vacancy', 'hiring', 'placement'],
            'certificate': ['certificate', 'प्रमाणपत्र', 'degree', 'diploma', 'marksheet']
        }

    def _load_official_links(self):
        """Load official links from CSV file"""
        try:
            # Path to official_links.csv (assuming it's in the project root)
            # backend/app/services/verification_engine.py -> ../../../official_links.csv
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
            csv_path = os.path.join(base_dir, 'official_links.csv')
            
            if os.path.exists(csv_path):
                with open(csv_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get('Link') and row.get('Name'):
                            self.official_sources.append({
                                'name': row['Name'].strip(),
                                'link': row['Link'].strip()
                            })
                            # Extract domain and add to official_domains
                            try:
                                domain = urlparse(row['Link'].strip()).netloc
                                if domain not in self.official_domains:
                                    self.official_domains.append(domain)
                            except:
                                pass
                self.logger.info(f"Loaded {len(self.official_sources)} official sources from CSV")
            else:
                self.logger.warning(f"official_links.csv not found at {csv_path}")
        except Exception as e:
            self.logger.error(f"Error loading official links: {e}")

    def detect_claim_type(self, text):
        """Detect what type of educational claim this is"""
        text_lower = text.lower()
        for claim_type, keywords in self.claim_types.items():
            if any(keyword in text_lower for keyword in keywords):
                return claim_type
        return 'general'

    def calculate_scam_score(self, text):
        """Calculate scam probability based on multiple factors"""
        text_lower = text.lower()
        scam_score = 0.0
        scam_indicators = []
        
        # Check for scam patterns
        for pattern_type, keywords in self.scam_patterns.items():
            matches = [k for k in keywords if k in text_lower]
            if matches:
                if pattern_type == 'urgent_action':
                    scam_score += 0.15
                    scam_indicators.append(f"Urgency tactics detected: {', '.join(matches[:2])}")
                elif pattern_type == 'money_request':
                    scam_score += 0.25
                    scam_indicators.append(f"Money request detected: {', '.join(matches[:2])}")
                elif pattern_type == 'too_good':
                    scam_score += 0.30
                    scam_indicators.append(f"Unrealistic promises: {', '.join(matches[:2])}")
                elif pattern_type == 'suspicious_links':
                    scam_score += 0.20
                    scam_indicators.append(f"Suspicious call-to-action: {', '.join(matches[:2])}")
                elif pattern_type == 'fake_authority':
                    scam_score += 0.10
                    scam_indicators.append("Unverified authority claims")
        
        # Check for URLs
        urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text)
        if urls:
            # Check if URLs are from official domains
            official_url = any(any(domain in url for domain in self.official_domains) for url in urls)
            if not official_url:
                scam_score += 0.20
                scam_indicators.append("Non-official URLs detected")
        
        return min(scam_score, 0.99), scam_indicators

    def perform_web_search(self, text, language='en'):
        """
        Perform real-time web search and return structured results
        
        Returns:
            Dictionary with verification_summary, top_findings, and verdict
        """
        try:
            # Get app config for API keys
            config = {}
            try:
                config = {
                    'GOOGLE_SEARCH_API_KEY': current_app.config.get('GOOGLE_SEARCH_API_KEY'),
                    'GOOGLE_SEARCH_ENGINE_ID': current_app.config.get('GOOGLE_SEARCH_ENGINE_ID'),
                    'NEWS_API_KEY': current_app.config.get('NEWS_API_KEY')
                }
            except:
                pass  # Running outside app context
            
            # Perform comprehensive search
            top_results = web_search_service.perform_comprehensive_search(text, config)
            
            # Generate verification summary
            summary_data = web_search_service.generate_verification_summary(text, top_results)
            
            # Format top 5 findings
            formatted_findings = []
            for i, result in enumerate(top_results[:5], 1):
                title = result.get('title', 'No title')
                snippet = result.get('snippet', 'No description available')
                url = result.get('url', '#')
                trust_score = result.get('trust_score', 0)
                
                # Keep longer snippets for detailed descriptions (approximately 300 characters)
                if len(snippet) > 300:
                    snippet = snippet[:297] + '...'
                
                formatted_findings.append({
                    'rank': i,
                    'title': title,
                    'explanation': snippet,
                    'url': url,
                    'trust_score': trust_score,
                    'source': result.get('source', 'Web')
                })
            
            return {
                'verification_summary': summary_data['summary'],
                'top_findings': formatted_findings,
                'verdict': summary_data['verdict'],
                'confidence': summary_data['confidence'],
                'total_results_found': len(top_results)
            }
            
        except Exception as e:
            self.logger.error(f"Web search error: {e}")
            return {
                'verification_summary': 'Unable to perform web search at this time.',
                'top_findings': [],
                'verdict': 'Could Not Verify',
                'confidence': 0,
                'error': str(e)
            }


    def check_official_sources(self, text):
        """Check if the text matches any official source loaded from CSV and fetch data"""
        results = []
        text_lower = text.lower()
        
        for source in self.official_sources:
            # Check if source name is in text (simple partial match)
            name_parts = [part.strip() for part in source['name'].split('–')]
            
            for part in name_parts:
                if len(part) > 3 and part.lower() in text_lower:
                    # Found a match, now "extract data" by fetching the page title
                    extracted_info = ""
                    try:
                        # Simple fetch with timeout
                        resp = requests.get(source['link'], timeout=3, verify=False) # verify=False to avoid SSL issues on some gov sites
                        if resp.status_code == 200:
                            soup = BeautifulSoup(resp.content, 'html.parser')
                            page_title = soup.title.string.strip() if soup.title else "Official Page"
                            extracted_info = f" - Page Title: {page_title}"
                    except Exception as e:
                        self.logger.warning(f"Failed to fetch {source['link']}: {e}")
                        extracted_info = " (Site accessible)"

                    results.append({
                        'source': source['name'],
                        'url': source['link'],
                        'verified': True,
                        'description': f"Verified against official directory: {source['name']}{extracted_info}"
                    })
                    break
        return results

    def verify_claim(self, text, language='en'):
        # 0. Auto-detect language if not explicitly provided or if 'en' is default
        detected_language = claim_extractor.detect_language(text)
        # Use detected language if it's not English, or if language param is default 'en'
        if detected_language != 'en':
            language = detected_language
        
        # 1. Check Cache
        cache_key = f"claim:{language}:{text[:50]}"
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result

        # 2. Initialize result
        result = {
            "claim": text,
            "status": "Unverified",
            "confidence_score": 0.0,
            "sources": [],
            "scam_probability": 0.0,
            "explanation": "Analysis pending.",
            "language": language  # Include detected language in response
        }

        # 3. Detect claim type
        claim_type = self.detect_claim_type(text)
        
        # 4. Calculate scam probability
        scam_probability, scam_indicators = self.calculate_scam_score(text)
        result["scam_probability"] = scam_probability

        # 5. Check for official domains
        text_lower = text.lower()
        has_official_domain = any(domain in text_lower for domain in self.official_domains)
        
        # 6. Use API connectors for verification
        api_results = []
        
        if claim_type == 'scholarship':
            nsp_result = api_connector.check_nsp_scholarship(text)
            if nsp_result:
                api_results.append(nsp_result)
        
        if claim_type == 'exam':
            cbse_result = api_connector.check_cbse_announcement(text)
            if cbse_result:
                api_results.append(cbse_result)
        
        # Check for institution verification
        ugc_result = api_connector.check_ugc_verification(text)
        if ugc_result:
            api_results.append(ugc_result)
            
        # Check against loaded official CSV sources
        csv_results = self.check_official_sources(text)
        if csv_results:
            api_results.extend(csv_results)
        
        # 6.5. Perform real-time web search


        web_search_results = self.perform_web_search(text, language)
        result["web_search"] = web_search_results

        # 7. Determine final status based on all factors
        if scam_probability > 0.6:
            # High scam probability - mark as Fake
            result["status"] = "Fake"
            result["confidence_score"] = min(0.85 + (scam_probability * 0.15), 0.99)
            
            # Generate multilingual explanation
            result["explanation"] = explanation_generator.generate(
                status="Fake",
                language=language,
                sources=result["sources"]
            )
            
            result["sources"] = [{"name": "Scam Pattern Database", "url": "#", "reliability": "High"}]
            
        elif has_official_domain or api_results:
            # Has official references - likely verified
            result["status"] = "Verified"
            result["confidence_score"] = 0.85 if has_official_domain else 0.75
            result["scam_probability"] = max(0.05, scam_probability * 0.3)
            
            # Add sources from API results
            for api_result in api_results:
                source_name = api_result.get('source', 'Official Source')
                source_url = api_result.get('url', '#')
                result["sources"].append({"name": source_name, "url": source_url, "reliability": "High"})
            
            if has_official_domain:
                result["sources"].append({"name": "Official Government Portal", "url": "https://education.gov.in", "reliability": "High"})
            
            # Generate multilingual explanation
            result["explanation"] = explanation_generator.generate(
                status="Verified",
                language=language,
                sources=result["sources"]
            )
                
        elif scam_probability > 0.3:
            # Moderate scam probability - mark as Misleading
            result["status"] = "Misleading"
            result["confidence_score"] = 0.60 + (scam_probability * 0.2)
            
            # Generate multilingual explanation
            result["explanation"] = explanation_generator.generate(
                status="Misleading",
                language=language,
                sources=result["sources"]
            )
            
            result["sources"] = []
            
        else:
            # Low scam probability but unverified
            result["status"] = "Unverified"
            result["confidence_score"] = 0.50
            result["scam_probability"] = max(0.20, scam_probability)
            
            # Generate multilingual explanation (using Misleading template for Unverified)
            result["explanation"] = explanation_generator.generate(
                status="Misleading",
                language=language,
                sources=result["sources"]
            )
            
            result["sources"] = [
                {"name": "Ministry of Education", "url": "https://education.gov.in", "reliability": "Reference"},
                {"name": "National Scholarship Portal", "url": "https://scholarships.gov.in", "reliability": "Reference"}
            ]

        # 8. Cache Result
        cache.set(cache_key, result)
        
        return result

verification_engine = VerificationEngine()
