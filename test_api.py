# -*- coding: utf-8 -*-
import requests
import json

BASE_URL = "http://localhost:8000"

def test_api(endpoint, method="GET", data=None):
    print(f"\n{'='*60}")
    print(f"Testing: {method} {endpoint}")
    print("="*60)
    
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=10)
        else:
            response = requests.post(f"{BASE_URL}{endpoint}", json=data, timeout=10)
        
        print(f"Status Code: {response.status_code}")
        print(f"Content-Type: {response.headers.get('Content-Type', 'N/A')}")
        
        try:
            json_data = response.json()
            print(f"Response (truncated): {str(json_data)[:500]}")
            return json_data
        except json.JSONDecodeError as e:
            print(f"JSON Decode Error: {e}")
            print(f"Raw Response (first 1000 chars):")
            print(response.text[:1000])
            return None
            
    except Exception as e:
        print(f"Request Error: {e}")
        return None

print("="*60)
print("API Testing Script")
print("="*60)

# Test 1: Homepage
test_api("/")

# Test 2: API stats summary
test_api("/api/stats/summary")

# Test 3: API cities
test_api("/api/cities")

# Test 4: API transfer stations
test_api("/api/stats/transfer-stations")

# Test 5: Map data
test_api("/api/map/china")

print("\n" + "="*60)
print("Testing complete")
print("="*60)
