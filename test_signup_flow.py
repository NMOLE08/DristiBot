"""
Quick test to verify signup flow works end-to-end
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_signup():
    print("\n" + "="*80)
    print("TESTING SIGNUP FLOW")
    print("="*80)
    
    # Test 1: Direct API call
    print("\n✅ TEST 1: Direct API Signup Call")
    payload = {
        "email": f"adhd_user_{int(time.time())}@test.com",
        "password": "SecurePass@123",
        "name": "ADHD Test User",
        "mode": "adhd",
        "interest_field": "gaming"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=payload)
    
    if response.status_code == 200:
        data = response.json()
        print(f"   ✓ Signup successful")
        print(f"   ✓ User ID: {data.get('user_id')}")
        print(f"   ✓ Mode: {data.get('mode')}")
        print(f"   ✓ Token received: {data.get('access_token')[:50]}...")
        return True
    else:
        print(f"   ✗ Signup failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return False

def test_frontend_connectivity():
    print("\n✅ TEST 2: Frontend Server Connectivity")
    try:
        response = requests.get("http://localhost:3000/Html/Signup.html")
        if response.status_code == 200:
            print(f"   ✓ Frontend serving on port 3000")
            print(f"   ✓ Signup.html accessible")
            return True
        else:
            print(f"   ✗ Frontend error: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ✗ Frontend not accessible: {e}")
        return False

def test_backend_connectivity():
    print("\n✅ TEST 3: Backend Server Connectivity")
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json={
            "email": "connectivity_test@test.com",
            "password": "Test@123",
            "name": "Test",
            "mode": "adhd",
            "interest_field": "test"
        })
        if response.status_code == 200:
            print(f"   ✓ Backend responding on port 8000")
            print(f"   ✓ Auth endpoint working")
            return True
        else:
            print(f"   ✗ Backend error: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ✗ Backend not accessible: {e}")
        return False

if __name__ == "__main__":
    results = {
        "Backend Connectivity": test_backend_connectivity(),
        "Frontend Connectivity": test_frontend_connectivity(),
        "Signup Flow": test_signup()
    }
    
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {test_name}")
    
    all_passed = all(results.values())
    print("\n" + ("="*80))
    if all_passed:
        print("✅ ALL TESTS PASSED - Signup flow is working!")
    else:
        print("⚠️  Some tests failed - check details above")
    print("="*80 + "\n")

