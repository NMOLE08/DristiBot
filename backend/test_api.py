#!/usr/bin/env python3
"""
Test script for Drishtikosh API endpoints with real Gemini AI
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n🔍 Testing Health Endpoint...")
    response = requests.get(f"{BASE_URL}/healthz")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def test_register_and_login():
    """Register a new user and login"""
    print("\n🔍 Testing Registration...")
    
    # Register
    user_data = {
        "email": f"testuser_{int(__import__('time').time())}@test.com",
        "password": "test123",
        "name": "Test ADHD User",
        "mode": "adhd",
        "preferred_language": "en",
        "interest_field": "cricket",
        "accessibility_prefs": {
            "short_answers": True,
            "simple_language": True
        }
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ User registered: {data['user_id']}")
        return data['user_id'], data['access_token']
    else:
        print(f"❌ Registration failed: {response.text}")
        return None, None

def test_start_session(user_id):
    """Start a learning session"""
    print("\n🔍 Testing Session Start...")
    
    response = requests.post(
        f"{BASE_URL}/session/start",
        json={"user_id": user_id}
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        session_id = data['session']['session_id']
        print(f"✅ Session started: {session_id}")
        return session_id
    else:
        print(f"❌ Session start failed: {response.text}")
        return None

def test_adhd_explanation(user_id, session_id):
    """Test ADHD explanation with real Gemini"""
    print("\n🔍 Testing ADHD Explanation with Gemini 1.5 Pro...")
    print("Topic: Black Holes")
    
    payload = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": "black holes",
        "language": "en",
        "interest_field": "cricket",
        "tts": False
    }
    
    response = requests.post(
        f"{BASE_URL}/brain/explanation",
        json=payload,
        timeout=30
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Got AI Response!")
        print(f"Response preview: {data['response'][:300]}...")
        print(f"\nFull response length: {len(data['response'])} characters")
        return True
    else:
        print(f"❌ Explanation failed: {response.text}")
        return False

def test_deaf_quiz(user_id, session_id):
    """Test Deaf mode quiz generation"""
    print("\n🔍 Testing Deaf Mode Quiz Generation...")
    print("Topic: Photosynthesis")
    
    payload = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": "photosynthesis",
        "language": "en",
        "difficulty": "medium"
    }
    
    response = requests.post(
        f"{BASE_URL}/brain/quiz",
        json=payload,
        timeout=30
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        quiz = data['quiz']
        print(f"\n✅ Quiz Generated!")
        print(f"Number of questions: {len(quiz['questions'])}")
        print(f"\nFirst question: {quiz['questions'][0]['question']}")
        print(f"Options: {quiz['questions'][0]['options']}")
        return True
    else:
        print(f"❌ Quiz generation failed: {response.text}")
        return False

def main():
    """Run all tests"""
    print("="*60)
    print("🚀 Drishtikosh API Testing with Real Gemini AI")
    print("="*60)
    
    # Test health
    if not test_health():
        print("\n❌ Health check failed! Exiting.")
        return
    
    # Register user
    user_id, token = test_register_and_login()
    if not user_id:
        print("\n❌ Registration failed! Exiting.")
        return
    
    # Start session
    session_id = test_start_session(user_id)
    if not session_id:
        print("\n❌ Session start failed! Exiting.")
        return
    
    # Test ADHD explanation
    adhd_success = test_adhd_explanation(user_id, session_id)
    
    # Test Deaf quiz
    quiz_success = test_deaf_quiz(user_id, session_id)
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    print(f"✅ Health: PASSED")
    print(f"✅ Registration: PASSED")
    print(f"✅ Session Start: PASSED")
    print(f"{'✅' if adhd_success else '❌'} ADHD Explanation: {'PASSED' if adhd_success else 'FAILED'}")
    print(f"{'✅' if quiz_success else '❌'} Deaf Quiz: {'PASSED' if quiz_success else 'FAILED'}")
    print("="*60)

if __name__ == "__main__":
    main()
