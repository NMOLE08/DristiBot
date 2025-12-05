#!/usr/bin/env python3
"""
Test script for Brain endpoints with real AI
Tests explanation, quiz, and image generation endpoints
"""

import requests
import json
import time

# Configuration
API_BASE_URL = "http://localhost:8000"
TEST_USER = {
    "email": "test@drishtikosh.com",
    "name": "Test User",
    "password": "testpass123",
    "mode": "adhd",
    "preferred_language": "en"
}

def print_section(title):
    """Print a section header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def register_and_login():
    """Register and login a test user"""
    print_section("1. Authentication")
    
    # Try to register
    print("Registering test user...")
    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/register",
            json=TEST_USER
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Registration successful")
            return data['access_token']
        elif response.status_code == 400:
            print("User already exists, trying login...")
        else:
            print(f"Registration failed: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Registration error: {e}")
    
    # Try to login
    print("Logging in...")
    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/login",
            json={
                "user_id": TEST_USER["email"],
                "password": TEST_USER["password"]
            }
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Login successful")
            print(f"  User ID: {data['user_id']}")
            print(f"  Mode: {data['mode']}")
            return data['access_token']
        else:
            print(f"✗ Login failed: {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print(f"✗ Login error: {e}")
        return None

def start_session(token):
    """Start a learning session"""
    print_section("2. Starting Session")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Decode token to get user_id (simple base64 decode of JWT payload)
    try:
        import base64
        parts = token.split('.')
        if len(parts) == 3:
            payload = parts[1]
            # Add padding if needed
            padding = 4 - len(payload) % 4
            if padding != 4:
                payload += '=' * padding
            decoded = base64.b64decode(payload)
            import json as j
            token_data = j.loads(decoded)
            user_id = token_data.get('sub') or token_data.get('user_id')
        else:
            user_id = "test_user_id"
    except:
        user_id = "test_user_id"
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/session/start",
            json={
                "user_id": user_id,
                "mode": "adhd"
            },
            headers=headers
        )
        if response.status_code == 200:
            data = response.json()
            session_id = data['id']
            print(f"✓ Session started: {session_id}")
            return session_id
        else:
            print(f"✗ Session start failed: {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print(f"✗ Session error: {e}")
        return None

def test_explanation(token, session_id):
    """Test explanation endpoint"""
    print_section("3. Testing Explanation Endpoint")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Get user_id from token
    try:
        import base64
        parts = token.split('.')
        payload_part = parts[1]
        padding = 4 - len(payload_part) % 4
        if padding != 4:
            payload_part += '=' * padding
        decoded = base64.b64decode(payload_part)
        import json as j
        token_data = j.loads(decoded)
        user_id = token_data.get('sub') or token_data.get('user_id')
    except:
        user_id = "test_user_id"
    
    payload = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": "Newton's First Law of Motion",
        "language": "en",
        "interest_field": "space",
        "context": None,
        "tts": False
    }
    
    print(f"Topic: {payload['topic']}")
    print("Calling /brain/explanation...")
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/brain/explanation",
            json=payload,
            headers=headers
        )
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Explanation received ({elapsed:.2f}s)")
            print(f"\nExplanation ({len(data['explanation'])} chars):")
            print("-" * 60)
            print(data['explanation'][:500] + "..." if len(data['explanation']) > 500 else data['explanation'])
            print("-" * 60)
            
            if data.get('image_url'):
                print(f"\n✓ Image generated: {data['image_url']}")
            else:
                print("\n! No image in response")
            
            if data.get('quiz'):
                print(f"\n✓ Quiz included:")
                print(f"  Question: {data['quiz']['question']}")
                print(f"  Options: {len(data['quiz'].get('options', []))} options")
            
            return True
        else:
            print(f"✗ Explanation failed: {response.status_code}")
            print(response.text)
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_quiz(token, session_id):
    """Test quiz endpoint"""
    print_section("4. Testing Quiz Endpoint")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Get user_id from token
    try:
        import base64
        parts = token.split('.')
        payload_part = parts[1]
        padding = 4 - len(payload_part) % 4
        if padding != 4:
            payload_part += '=' * padding
        decoded = base64.b64decode(payload_part)
        import json as j
        token_data = j.loads(decoded)
        user_id = token_data.get('sub') or token_data.get('user_id')
    except:
        user_id = "test_user_id"
    
    payload = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": "Newton's First Law of Motion",
        "explanation_text": "Objects at rest stay at rest, objects in motion stay in motion unless acted upon by an external force.",
        "num_questions": 3,
        "difficulty": "medium",
        "language": "en",
        "interest_field": "space",
        "tts": False
    }
    
    print(f"Topic: {payload['topic']}")
    print(f"Questions: {payload['num_questions']}")
    print("Calling /brain/quiz...")
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/brain/quiz",
            json=payload,
            headers=headers
        )
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Quiz generated ({elapsed:.2f}s)")
            print(f"\nQuestions received: {len(data.get('questions', []))}")
            
            for i, q in enumerate(data.get('questions', []), 1):
                print(f"\n[Question {i}]")
                print(f"Q: {q['question']}")
                print(f"Options: {', '.join(q.get('options', {}).keys())}")
                print(f"Correct: {q.get('correct_option', 'N/A')}")
            
            return True
        else:
            print(f"✗ Quiz failed: {response.status_code}")
            print(response.text)
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_image(token, session_id):
    """Test image generation endpoint"""
    print_section("5. Testing Image Generation")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Get user_id from token
    try:
        import base64
        parts = token.split('.')
        payload_part = parts[1]
        padding = 4 - len(payload_part) % 4
        if padding != 4:
            payload_part += '=' * padding
        decoded = base64.b64decode(payload_part)
        import json as j
        token_data = j.loads(decoded)
        user_id = token_data.get('sub') or token_data.get('user_id')
    except:
        user_id = "test_user_id"
    
    payload = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": "Newton's First Law of Motion",
        "language": "en",
        "interest_field": "space",
        "description": "A soccer ball floating in space with no forces acting on it, illustrating Newton's First Law"
    }
    
    print(f"Description: {payload['description']}")
    print("Calling /brain/image...")
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/brain/image",
            json=payload,
            headers=headers
        )
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Image generated ({elapsed:.2f}s)")
            print(f"  URL: {data.get('image_url', 'N/A')}")
            return True
        else:
            print(f"✗ Image generation failed: {response.status_code}")
            print(response.text)
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "🧠 DRISHTIKOSH BRAIN ENDPOINTS TEST 🧠".center(60))
    
    # Step 1: Authenticate
    token = register_and_login()
    if not token:
        print("\n✗ Failed to authenticate. Exiting.")
        return
    
    # Step 2: Start session
    session_id = start_session(token)
    if not session_id:
        print("\n✗ Failed to start session. Exiting.")
        return
    
    # Step 3: Test endpoints
    results = {
        "Explanation": test_explanation(token, session_id),
        "Quiz": test_quiz(token, session_id),
        "Image": test_image(token, session_id)
    }
    
    # Summary
    print_section("TEST SUMMARY")
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {test_name}: {status}")
    
    total = len(results)
    passed = sum(results.values())
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Backend is ready.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check errors above.")

if __name__ == "__main__":
    main()
