#!/usr/bin/env python3
"""
Diagnostic script to test Drishtikosh backend endpoints and identify issues.
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def test_health():
    """Test if backend is running"""
    print_section("1. Testing Backend Health")
    try:
        r = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"✅ Backend is running")
        print(f"Response: {json.dumps(r.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Backend health check failed: {e}")
        return False

def test_login():
    """Test login and return tokens"""
    print_section("2. Testing Login")
    try:
        payload = {
            "user_id": "test@drishtikosh.com",
            "password": "testpass123"
        }
        r = requests.post(f"{BASE_URL}/auth/login", json=payload)
        
        if r.status_code == 200:
            data = r.json()
            print(f"✅ Login successful")
            print(f"User ID: {data.get('user_id')}")
            print(f"Token: {data.get('access_token')[:50]}...")
            return data.get('access_token'), data.get('user_id')
        else:
            print(f"❌ Login failed: {r.status_code}")
            print(f"Response: {r.text}")
            return None, None
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None, None

def test_session(token, user_id):
    """Test session creation"""
    print_section("3. Testing Session Creation")
    if not token or not user_id:
        print("⚠️ Skipping - no valid token/user_id")
        return None
    
    try:
        payload = {
            "user_id": user_id,
            "mode": "adhd"
        }
        headers = {
            "Authorization": f"Bearer {token}"
        }
        r = requests.post(f"{BASE_URL}/session/start", json=payload, headers=headers)
        
        if r.status_code == 200:
            data = r.json()
            session_id = data.get('id')  # Note: backend returns 'id' not 'session_id'
            print(f"✅ Session created successfully")
            print(f"Session ID: {session_id}")
            print(f"Response keys: {list(data.keys())}")
            return session_id
        else:
            print(f"❌ Session creation failed: {r.status_code}")
            print(f"Response: {r.text}")
            return None
    except Exception as e:
        print(f"❌ Session error: {e}")
        return None

def test_explanation(token, user_id, session_id):
    """Test explanation endpoint"""
    print_section("4. Testing Explanation Endpoint")
    if not all([token, user_id, session_id]):
        print("⚠️ Skipping - missing required parameters")
        return None
    
    try:
        payload = {
            "user_id": user_id,
            "session_id": session_id,
            "topic": "Photosynthesis",
            "language": "en",
            "interest_field": "biology",
            "context": None,
            "tts": False
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        print(f"Sending request to: {BASE_URL}/brain/explanation")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        r = requests.post(f"{BASE_URL}/brain/explanation", json=payload, headers=headers, timeout=30)
        
        if r.status_code == 200:
            data = r.json()
            print(f"✅ Explanation generated successfully")
            print(f"Response keys: {list(data.keys())}")
            print(f"Has explanation: {bool(data.get('explanation'))}")
            print(f"Explanation length: {len(data.get('explanation', ''))} chars")
            print(f"Has image_url: {bool(data.get('image_url'))}")
            print(f"Image URL: {data.get('image_url')}")
            print(f"Has quiz: {bool(data.get('quiz'))}")
            return data
        else:
            print(f"❌ Explanation failed: {r.status_code}")
            print(f"Response: {r.text}")
            return None
    except Exception as e:
        print(f"❌ Explanation error: {e}")
        return None

def test_quiz(token, user_id, session_id):
    """Test quiz endpoint"""
    print_section("5. Testing Quiz Endpoint")
    if not all([token, user_id, session_id]):
        print("⚠️ Skipping - missing required parameters")
        return None
    
    try:
        payload = {
            "user_id": user_id,
            "session_id": session_id,
            "topic": "Photosynthesis",
            "explanation_text": "Plants convert sunlight into energy",
            "num_questions": 1,
            "difficulty": "medium",
            "language": "en",
            "interest_field": "biology",
            "tts": False
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        r = requests.post(f"{BASE_URL}/brain/quiz", json=payload, headers=headers, timeout=30)
        
        if r.status_code == 200:
            data = r.json()
            print(f"✅ Quiz generated successfully")
            print(f"Number of questions: {len(data.get('questions', []))}")
            if data.get('questions'):
                print(f"First question: {data['questions'][0].get('question', '')[:100]}...")
            return data
        else:
            print(f"❌ Quiz failed: {r.status_code}")
            print(f"Response: {r.text}")
            return None
    except Exception as e:
        print(f"❌ Quiz error: {e}")
        return None

def main():
    print("\n" + "="*60)
    print("  DRISHTIKOSH BACKEND DIAGNOSTIC SCRIPT")
    print("="*60)
    
    # Run all tests
    if not test_health():
        print("\n❌ Backend is not running. Please start it first.")
        sys.exit(1)
    
    token, user_id = test_login()
    if not token:
        print("\n❌ Login failed. Cannot proceed with other tests.")
        sys.exit(1)
    
    session_id = test_session(token, user_id)
    if not session_id:
        print("\n❌ Session creation failed. Cannot proceed with brain tests.")
        sys.exit(1)
    
    explanation = test_explanation(token, user_id, session_id)
    quiz = test_quiz(token, user_id, session_id)
    
    # Summary
    print_section("TEST SUMMARY")
    results = {
        "Backend Health": "✅" if test_health else "❌",
        "Login": "✅" if token else "❌",
        "Session Creation": "✅" if session_id else "❌",
        "Explanation": "✅" if explanation else "❌",
        "Quiz": "✅" if quiz else "❌"
    }
    
    for test, status in results.items():
        print(f"{status} {test}")
    
    # Key findings
    print_section("KEY FINDINGS")
    if session_id:
        print(f"⚠️  IMPORTANT: Backend returns 'id' not 'session_id' in session response")
        print(f"   Frontend must use response.id, not response.session_id")
    
    if explanation and explanation.get('image_url'):
        print(f"✅ Image generation working: {explanation['image_url']}")
    elif explanation:
        print(f"⚠️  No image_url in explanation response")
    
    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    main()
