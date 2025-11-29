"""
Simple test to check if server is responding
"""
import requests

try:
    print("Testing server connection...")
    response = requests.post(
        'http://localhost:5000/api/check',
        json={
            'text': 'सरकार सभी छात्रों को मुफ्त लैपटॉप दे रही है। अभी रजिस्टर करें और 500 रुपये का पंजीकरण शुल्क भुगतान करें।',
            'language': 'en'
        },
        timeout=5
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"\nResponse:")
    import json
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    
except requests.exceptions.ConnectionError as e:
    print(f"Connection Error: {e}")
    print("\nServer might not be running. Please start the server with: python run.py")
except Exception as e:
    print(f"Error: {e}")
