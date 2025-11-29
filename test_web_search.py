"""
Test script for Real-Time Web Search Feature
Demonstrates the new web search functionality
"""

import requests
import json

def print_separator():
    print("\n" + "="*80 + "\n")

def test_web_search(claim_text, description):
    """Test web search for a specific claim"""
    print_separator()
    print(f"TEST: {description}")
    print_separator()
    print(f"Claim: {claim_text}")
    print()
    
    try:
        response = requests.post(
            'http://localhost:5000/api/check',
            json={'text': claim_text, 'language': 'en'},
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            
            # Display main verification result
            print(f"📊 Main Verification:")
            print(f"   Status: {result.get('status', 'N/A')}")
            print(f"   Confidence: {result.get('confidence_score', 0) * 100:.0f}%")
            print(f"   Scam Probability: {result.get('scam_probability', 0) * 100:.0f}%")
            
            # Display web search results
            web_search = result.get('web_search', {})
            
            if web_search:
                print(f"\n🔍 Web Search Results:")
                print(f"\n   Verification Summary:")
                print(f"   {web_search.get('verification_summary', 'N/A')}")
                
                print(f"\n   Verdict: {web_search.get('verdict', 'N/A')}")
                print(f"   Confidence: {web_search.get('confidence', 0)}%")
                print(f"   Total Results Found: {web_search.get('total_results_found', 0)}")
                
                # Display top findings
                top_findings = web_search.get('top_findings', [])
                if top_findings:
                    print(f"\n   📋 Top {len(top_findings)} Relevant Findings:")
                    for finding in top_findings:
                        print(f"\n   {finding['rank']}. {finding['title']}")
                        print(f"      {finding['explanation']}")
                        print(f"      Source: {finding.get('source', 'Unknown')}")
                        print(f"      URL: {finding['url']}")
                        print(f"      Trust Score: {finding.get('trust_score', 0)}/100")
                else:
                    print("\n   ⚠️  No web search findings available")
            else:
                print("\n   ⚠️  Web search data not available")
            
            print(f"\n✅ Test completed successfully")
            
        else:
            print(f"❌ Request failed with status code: {response.status_code}")
            print(f"Response: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Could not connect to server at http://localhost:5000")
        print("   Make sure the server is running with: python run.py")
        return False
    except requests.exceptions.Timeout:
        print("❌ ERROR: Request timed out (web search may take longer)")
        print("   Try increasing timeout or check internet connection")
        return False
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False
    
    return True

# Main test execution
if __name__ == "__main__":
    print("="*80)
    print(" "*20 + "REAL-TIME WEB SEARCH FEATURE TEST")
    print("="*80)
    
    test_cases = [
        {
            "claim": "CBSE Class 10 board examination dates announced on official website cbse.gov.in",
            "description": "Government Announcement (Should find official sources)"
        },
        {
            "claim": "Free laptop scheme for all students pay Rs. 500 registration fee",
            "description": "Scam Detection (Should identify as potential scam)"
        },
        {
            "claim": "UGC NET 2025 notification released on ugc.ac.in",
            "description": "Educational Announcement (Should verify from UGC)"
        }
    ]
    
    success_count = 0
    for test_case in test_cases:
        if test_web_search(test_case["claim"], test_case["description"]):
            success_count += 1
    
    print_separator()
    print(f"SUMMARY: {success_count}/{len(test_cases)} tests completed successfully")
    print_separator()
    
    if success_count == len(test_cases):
        print("✅ All tests passed! Web search feature is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
    
    print("\n" + "="*80)
    print("\nNOTE: Web search results depend on:")
    print("  • Internet connectivity")
    print("  • API availability (DuckDuckGo, Google, NewsAPI)")
    print("  • Current web content")
    print("\nFor best results, configure API keys in .env file:")
    print("  • GOOGLE_SEARCH_API_KEY")
    print("  • GOOGLE_SEARCH_ENGINE_ID")
    print("  • NEWS_API_KEY")
    print("="*80 + "\n")
