"""
Test script to verify multilingual responses
"""
import requests
import json

# Test cases with different languages
test_cases = [
    {
        "name": "Hindi - Free Laptop Scam",
        "text": "सरकार सभी छात्रों को मुफ्त लैपटॉप दे रही है। अभी रजिस्टर करें और 500 रुपये का पंजीकरण शुल्क भुगतान करें।",
        "expected_language": "hi",
        "expected_status": "Fake"
    },
    {
        "name": "English - CBSE Announcement",
        "text": "CBSE Class 10 board examination dates announced on official website cbse.gov.in",
        "expected_language": "en",
        "expected_status": "Verified"
    },
    {
        "name": "Tamil - Free Laptop Scam",
        "text": "இலவச மடிக்கணினி திட்டம். அனைத்து மாணவர்களுக்கும். 500 ரூபாய் பதிவு கட்டணம்.",
        "expected_language": "ta",
        "expected_status": "Fake"
    }
]

print("=" * 80)
print("MULTILINGUAL VERIFICATION TEST")
print("=" * 80)

for i, test in enumerate(test_cases, 1):
    print(f"\n{'='*80}")
    print(f"Test {i}: {test['name']}")
    print(f"{'='*80}")
    print(f"Input: {test['text'][:100]}...")
    
    try:
        response = requests.post(
            'http://localhost:5000/api/check',
            json={'text': test['text'], 'language': 'en'},  # Send 'en' to test auto-detection
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"\n✓ Status: {result.get('status', 'N/A')}")
            print(f"✓ Detected Language: {result.get('language', 'N/A')}")
            print(f"✓ Confidence: {result.get('confidence_score', 0) * 100:.0f}%")
            print(f"✓ Scam Probability: {result.get('scam_probability', 0) * 100:.0f}%")
            print(f"\n📝 Explanation:")
            print(f"   {result.get('explanation', 'N/A')}")
            
            # Verify expectations
            detected_lang = result.get('language', '')
            status = result.get('status', '')
            
            if detected_lang == test['expected_language']:
                print(f"\n✅ Language detection: PASS (Expected: {test['expected_language']}, Got: {detected_lang})")
            else:
                print(f"\n❌ Language detection: FAIL (Expected: {test['expected_language']}, Got: {detected_lang})")
            
            if status == test['expected_status']:
                print(f"✅ Status verification: PASS (Expected: {test['expected_status']}, Got: {status})")
            else:
                print(f"❌ Status verification: FAIL (Expected: {test['expected_status']}, Got: {status})")
                
        else:
            print(f"\n❌ Request failed with status code: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERROR: Could not connect to server at http://localhost:5000")
        print("   Make sure the server is running!")
        break
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

print(f"\n{'='*80}")
print("TEST COMPLETED")
print(f"{'='*80}\n")
