"""
Real-time Web Search Service for Claim Verification
Performs web searches using multiple APIs and ranks results by relevance and trustworthiness
"""

import requests
import logging
from datetime import datetime
from urllib.parse import quote_plus
import re

class WebSearchService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Trusted domain rankings (higher = more trustworthy)
        self.domain_trust_scores = {
            # Government domains (highest trust)
            'gov.in': 100,
            'nic.in': 100,
            'education.gov.in': 100,
            'mhrd.gov.in': 100,
            'ugc.ac.in': 95,
            'aicte-india.org': 95,
            'cbse.gov.in': 95,
            'cbse.nic.in': 95,
            'nta.ac.in': 95,
            'scholarships.gov.in': 95,
            'india.gov.in': 95,
            
            # Educational institutions
            'ac.in': 80,
            'edu.in': 80,
            
            # News organizations
            'thehindu.com': 75,
            'indianexpress.com': 75,
            'hindustantimes.com': 75,
            'timesofindia.com': 70,
            'ndtv.com': 70,
            'bbc.com': 85,
            'reuters.com': 85,
            
            # Fact-checking sites
            'factchecker.in': 90,
            'altnews.in': 85,
            'boomlive.in': 85,
            'thequint.com': 75,
            
            # Default
            'default': 50
        }
    
    def get_domain_trust_score(self, url):
        """Calculate trust score based on domain"""
        try:
            from urllib.parse import urlparse
            domain = urlparse(url).netloc.lower()
            
            # Check for exact matches
            for trusted_domain, score in self.domain_trust_scores.items():
                if trusted_domain in domain:
                    return score
            
            # Check for .gov.in domains
            if '.gov.in' in domain or '.nic.in' in domain:
                return 95
            
            # Check for .ac.in or .edu.in
            if '.ac.in' in domain or '.edu.in' in domain:
                return 80
            
            return self.domain_trust_scores['default']
        except:
            return self.domain_trust_scores['default']
    
    def search_duckduckgo_html(self, query, max_results=10):
        """
        Search using DuckDuckGo HTML scraping (more reliable than API)
        """
        try:
            url = "https://html.duckduckgo.com/html/"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            data = {'q': query}
            
            response = requests.post(url, data=data, headers=headers, timeout=10)
            
            if response.status_code == 200:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, 'html.parser')
                results = []
                
                # Find all result divs
                result_divs = soup.find_all('div', class_='result')
                
                for div in result_divs[:max_results]:
                    try:
                        # Extract title and URL
                        title_elem = div.find('a', class_='result__a')
                        if not title_elem:
                            continue
                        
                        title = title_elem.get_text(strip=True)
                        url_link = title_elem.get('href', '')
                        
                        # Extract snippet
                        snippet_elem = div.find('a', class_='result__snippet')
                        snippet = snippet_elem.get_text(strip=True) if snippet_elem else ''
                        
                        # If snippet is too short, try to get more context
                        if len(snippet) < 50:
                            desc_elem = div.find('div', class_='result__snippet')
                            if desc_elem:
                                snippet = desc_elem.get_text(strip=True)
                        
                        if title and url_link:
                            results.append({
                                'title': title,
                                'snippet': snippet,
                                'url': url_link,
                                'source': 'DuckDuckGo'
                            })
                    except Exception as e:
                        continue
                
                return results
            
            return []
            
        except Exception as e:
            self.logger.error(f"DuckDuckGo HTML search error: {e}")
            return []
    
    def search_duckduckgo(self, query, max_results=10):
        """
        Search using DuckDuckGo API (free, no API key required)
        Falls back to HTML scraping if API doesn't return enough results
        """
        try:
            # Try HTML scraping first (more reliable)
            html_results = self.search_duckduckgo_html(query, max_results)
            if len(html_results) >= 3:
                return html_results
            
            # Fallback to API
            url = "https://api.duckduckgo.com/"
            params = {
                'q': query,
                'format': 'json',
                'no_html': 1,
                'skip_disambig': 1
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                # Get abstract
                if data.get('Abstract'):
                    results.append({
                        'title': data.get('Heading', 'Summary'),
                        'snippet': data.get('Abstract', ''),
                        'url': data.get('AbstractURL', ''),
                        'source': 'DuckDuckGo'
                    })
                
                # Get related topics
                for topic in data.get('RelatedTopics', [])[:max_results]:
                    if isinstance(topic, dict) and 'Text' in topic:
                        results.append({
                            'title': topic.get('Text', '')[:100],
                            'snippet': topic.get('Text', ''),
                            'url': topic.get('FirstURL', ''),
                            'source': 'DuckDuckGo'
                        })
                
                # Combine with HTML results
                all_results = html_results + results
                return all_results[:max_results]
            
            return html_results
            
        except Exception as e:
            self.logger.error(f"DuckDuckGo search error: {e}")
            return []
    
    def search_serpapi(self, query, api_key=None, max_results=10):
        """
        Search using SerpAPI (Google Search API alternative)
        """
        try:
            if not api_key:
                return []
            
            url = "https://serpapi.com/search"
            params = {
                'q': query,
                'api_key': api_key,
                'engine': 'google',
                'num': max_results
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for item in data.get('organic_results', []):
                    results.append({
                        'title': item.get('title', ''),
                        'snippet': item.get('snippet', ''),
                        'url': item.get('link', ''),
                        'source': 'Google Search'
                    })
                
                return results
            
            return []
            
        except Exception as e:
            self.logger.error(f"SerpAPI search error: {e}")
            return []
    
    def search_google_custom(self, query, api_key=None, search_engine_id=None, max_results=10):
        """
        Search using Google Custom Search API
        Requires API key and Search Engine ID
        """
        try:
            if not api_key or not search_engine_id:
                self.logger.warning("Google Custom Search API credentials not configured")
                return []
            
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': api_key,
                'cx': search_engine_id,
                'q': query,
                'num': min(max_results, 10)
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for item in data.get('items', []):
                    # Get longer snippet if available
                    snippet = item.get('snippet', '')
                    if 'htmlSnippet' in item and len(snippet) < 100:
                        snippet = item.get('htmlSnippet', '').replace('<b>', '').replace('</b>', '')
                    
                    results.append({
                        'title': item.get('title', ''),
                        'snippet': snippet,
                        'url': item.get('link', ''),
                        'source': 'Google Search'
                    })
                
                return results
            
            return []
            
        except Exception as e:
            self.logger.error(f"Google Custom Search error: {e}")
            return []
    
    def search_news_api(self, query, api_key=None, max_results=5):
        """
        Search news articles using NewsAPI
        """
        try:
            if not api_key:
                self.logger.warning("NewsAPI key not configured")
                return []
            
            url = "https://newsapi.org/v2/everything"
            params = {
                'apiKey': api_key,
                'q': query,
                'language': 'en',
                'sortBy': 'relevancy',
                'pageSize': max_results
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for article in data.get('articles', []):
                    # Combine description and content for longer snippet
                    description = article.get('description', '')
                    content = article.get('content', '')
                    
                    snippet = description
                    if content and len(description) < 100:
                        snippet = description + ' ' + content[:200]
                    
                    results.append({
                        'title': article.get('title', ''),
                        'snippet': snippet,
                        'url': article.get('url', ''),
                        'source': article.get('source', {}).get('name', 'News'),
                        'published_at': article.get('publishedAt', '')
                    })
                
                return results
            
            return []
            
        except Exception as e:
            self.logger.error(f"NewsAPI search error: {e}")
            return []
    
    def search_government_portals(self, query):
        """
        Search specifically on government portals using multiple methods
        """
        results = []
        gov_sites = [
            'site:gov.in',
            'site:nic.in',
            'site:scholarships.gov.in',
            'site:education.gov.in',
            'site:ugc.ac.in',
            'site:cbse.gov.in'
        ]
        
        # Search each government site
        for site in gov_sites[:4]:  # Increased from 3 to 4
            search_query = f"{query} {site}"
            site_results = self.search_duckduckgo_html(search_query, max_results=3)
            results.extend(site_results)
        
        return results
    
    def calculate_relevance_score(self, result, query):
        """
        Calculate relevance score based on query match
        """
        query_terms = query.lower().split()
        title = result.get('title', '').lower()
        snippet = result.get('snippet', '').lower()
        
        score = 0
        
        # Check title matches (higher weight)
        for term in query_terms:
            if term in title:
                score += 10
            if term in snippet:
                score += 5
        
        # Bonus for exact phrase match
        if query.lower() in title:
            score += 20
        if query.lower() in snippet:
            score += 10
        
        return score
    
    def rank_results(self, results, query):
        """
        Rank results by combining relevance and trustworthiness
        """
        ranked_results = []
        
        for result in results:
            trust_score = self.get_domain_trust_score(result.get('url', ''))
            relevance_score = self.calculate_relevance_score(result, query)
            
            # Combined score: 60% trust, 40% relevance
            combined_score = (trust_score * 0.6) + (relevance_score * 0.4)
            
            result['trust_score'] = trust_score
            result['relevance_score'] = relevance_score
            result['combined_score'] = combined_score
            
            ranked_results.append(result)
        
        # Sort by combined score (descending)
        ranked_results.sort(key=lambda x: x['combined_score'], reverse=True)
        
        return ranked_results
    
    def perform_comprehensive_search(self, query, config=None):
        """
        Perform comprehensive search across multiple sources
        
        Args:
            query: Search query
            config: Configuration dict with API keys
        
        Returns:
            Top 5 ranked, verified results
        """
        all_results = []
        
        # 1. Search government portals first (highest priority)
        gov_results = self.search_government_portals(query)
        all_results.extend(gov_results)
        
        # 2. Search using DuckDuckGo (free, no API key)
        ddg_results = self.search_duckduckgo(query, max_results=10)
        all_results.extend(ddg_results)
        
        # 3. Search using Google Custom Search (if configured)
        if config and config.get('GOOGLE_SEARCH_API_KEY'):
            google_results = self.search_google_custom(
                query,
                api_key=config.get('GOOGLE_SEARCH_API_KEY'),
                search_engine_id=config.get('GOOGLE_SEARCH_ENGINE_ID'),
                max_results=10
            )
            all_results.extend(google_results)
        
        # 4. Search news articles (if configured)
        if config and config.get('NEWS_API_KEY'):
            news_results = self.search_news_api(
                query,
                api_key=config.get('NEWS_API_KEY'),
                max_results=5
            )
            all_results.extend(news_results)
        
        # Remove duplicates based on URL
        unique_results = []
        seen_urls = set()
        
        for result in all_results:
            url = result.get('url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(result)
        
        # Rank results
        ranked_results = self.rank_results(unique_results, query)
        
        # Return top 5
        return ranked_results[:5]
    
    def generate_verification_summary(self, query, top_results):
        """
        Generate verification summary based on search results
        """
        if not top_results:
            return {
                'summary': 'Insufficient official information found to verify this claim.',
                'verdict': 'Could Not Verify',
                'confidence': 0
            }
        
        # Analyze top results
        avg_trust_score = sum(r.get('trust_score', 0) for r in top_results) / len(top_results)
        has_gov_source = any(r.get('trust_score', 0) >= 90 for r in top_results)
        
        # Determine verdict
        if has_gov_source and avg_trust_score >= 80:
            verdict = 'Likely True'
            summary = 'Multiple trusted sources, including government portals, confirm this information.'
            confidence = 85
        elif avg_trust_score >= 70:
            verdict = 'Likely True'
            summary = 'Credible sources support this claim, though official confirmation may be limited.'
            confidence = 70
        elif avg_trust_score >= 50:
            verdict = 'Could Not Verify'
            summary = 'Mixed or limited information available. Exercise caution and verify independently.'
            confidence = 50
        else:
            verdict = 'Potential Scam'
            summary = 'No credible sources found. This claim appears suspicious or unverified.'
            confidence = 30
        
        # Check for scam indicators in results
        scam_keywords = ['scam', 'fake', 'fraud', 'hoax', 'false', 'misleading']
        for result in top_results:
            snippet = result.get('snippet', '').lower()
            if any(keyword in snippet for keyword in scam_keywords):
                verdict = 'Likely False'
                summary = 'Evidence suggests this claim may be false or misleading.'
                confidence = 75
                break
        
        return {
            'summary': summary,
            'verdict': verdict,
            'confidence': confidence,
            'avg_trust_score': avg_trust_score
        }

web_search_service = WebSearchService()
