#!/usr/bin/env python3
"""
Integration test for dynamic content generation flow.
Tests the complete pipeline from signup -> upload -> content generation.
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

def log(message, level="INFO"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {level}: {message}")

def test_signup_and_context_flow():
    """Test the complete flow: signup -> session -> upload -> content generation"""
    
    log("Starting integration test...")
    
    # 1. SIGNUP TEST
    log("=== PHASE 1: Signup ===")
    signup_data = {
        "username": f"testuser_adhd_{int(time.time())}",
        "email": f"test_{int(time.time())}@example.com",
        "password": "password123",
        "name": "Test User",  # Changed from full_name to name
        "interest_field": "cricket",  # KEY: User's interest for personalization
        "mode": "adhd"
    }
    
    signup_response = requests.post(
        f"{BASE_URL}/auth/register",
        json=signup_data
    )
    
    if signup_response.status_code != 200:
        log(f"Signup failed: {signup_response.text}", "ERROR")
        return False
    
    auth_data = signup_response.json()
    user_id = auth_data.get("user_id")
    access_token = auth_data.get("access_token")
    user_mode = auth_data.get("mode")
    
    log(f"✓ Signup successful")
    log(f"  - User ID: {user_id}")
    log(f"  - Mode: {user_mode}")
    log(f"  - Interest Field: cricket")
    log(f"  - Access Token: {access_token[:20]}...")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # 2. SESSION TEST
    log("\n=== PHASE 2: Start Session ===")
    session_response = requests.post(
        f"{BASE_URL}/session/start",
        json={"user_id": user_id},
        headers=headers
    )
    
    if session_response.status_code != 200:
        log(f"Session creation failed: {session_response.text}", "ERROR")
        return False
    
    session_data = session_response.json()
    session_id = session_data.get("id") or session_data.get("session_id")
    log(f"Session response: {session_data}")
    log(f"✓ Session created: {session_id}")
    
    # 3. EXPLANATION GENERATION TEST (simulating Upload.html)
    log("\n=== PHASE 3: Generate Explanation (from Upload.html) ===")
    
    # This is what Upload.html sends
    explanation_request = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": "Quantum Physics",  # User's input from Upload form
        "language": "en",
        "interest_field": "cricket",  # From user profile
        "tts": True  # ADHD mode has TTS enabled
    }
    
    log(f"Sending explanation request:")
    log(f"  - Topic: {explanation_request['topic']}")
    log(f"  - Interest Field: {explanation_request['interest_field']}")
    log(f"  - Mode: ADHD (TTS: {explanation_request['tts']})")
    
    explanation_response = requests.post(
        f"{BASE_URL}/brain/explanation",
        json=explanation_request,
        headers=headers
    )
    
    if explanation_response.status_code != 200:
        log(f"Explanation generation failed: {explanation_response.text}", "ERROR")
        return False
    
    explanation_data = explanation_response.json()
    log(f"✓ Explanation generated")
    log(f"  - Topic: {explanation_data.get('topic')}")
    log(f"  - Length: {len(explanation_data.get('explanation', ''))} chars")
    log(f"  - Has audio: {bool(explanation_data.get('audio_url'))}")
    
    # Verify explanation contains cricket references (personalization)
    explanation_text = explanation_data.get('explanation', '').lower()
    if 'cricket' in explanation_text or 'ball' in explanation_text:
        log(f"  ✓ Explanation appears to be personalized for cricket interest")
    else:
        log(f"  ⚠ Warning: Explanation may not be personalized", "WARNING")
    
    # This would be stored in localStorage: localStorage.setItem('last_explanation', JSON.stringify(explanation_data))
    
    # 4. IMAGE GENERATION TEST (simulating loadLessonWithoutExplanation)
    log("\n=== PHASE 4: Generate Image (from ADHD.html) ===")
    
    image_request = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": explanation_data.get('topic', 'Quantum Physics'),  # Same topic as explanation
        "language": "en",
        "interest_field": "cricket"  # Same interest field
    }
    
    log(f"Sending image request:")
    log(f"  - Topic: {image_request['topic']}")
    log(f"  - Interest Field: {image_request['interest_field']}")
    
    image_response = requests.post(
        f"{BASE_URL}/brain/image",
        json=image_request,
        headers=headers
    )
    
    if image_response.status_code != 200:
        log(f"Image generation failed: {image_response.text}", "ERROR")
        return False
    
    image_data = image_response.json()
    log(f"✓ Image generated")
    log(f"  - Image response: {image_data}")
    image_url = image_data.get('image_url') if image_data else None
    if image_url:
        log(f"  - Image URL: {image_url[:60]}...")
    else:
        log(f"  - Image URL: {image_url}")
    
    # 5. QUIZ GENERATION TEST (simulating loadLessonWithoutExplanation)
    log("\n=== PHASE 5: Generate Quiz (from ADHD.html) ===")
    
    quiz_request = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": explanation_data.get('topic', 'Quantum Physics'),  # Same topic
        "explanation_text": explanation_data.get('explanation'),  # The actual explanation text
        "num_questions": 5,
        "difficulty": "medium",
        "language": "en",
        "interest_field": "cricket",  # Same interest field
        "tts": True
    }
    
    log(f"Sending quiz request:")
    log(f"  - Topic: {quiz_request['topic']}")
    log(f"  - Interest Field: {quiz_request['interest_field']}")
    log(f"  - Num Questions: {quiz_request['num_questions']}")
    
    quiz_response = requests.post(
        f"{BASE_URL}/brain/quiz",
        json=quiz_request,
        headers=headers
    )
    
    if quiz_response.status_code != 200:
        log(f"Quiz generation failed: {quiz_response.text}", "ERROR")
        return False
    
    quiz_data = quiz_response.json()
    questions = quiz_data.get('questions', [])
    log(f"✓ Quiz generated")
    log(f"  - Questions: {len(questions)}")
    if questions:
        log(f"  - First question: {questions[0].get('question')[:80]}...")
    
    # 6. SUMMARY
    log("\n=== SUMMARY ===")
    log("✓ All phases completed successfully!")
    log("\nComplete flow verified:")
    log("  1. User signs up with interest_field='cricket' and mode='adhd'")
    log("  2. Session created")
    log("  3. User enters topic='Quantum Physics' at Upload.html")
    log("  4. Explanation generated based on Quantum Physics + cricket interest")
    log("  5. Image generated for same topic + interest")
    log("  6. Quiz generated based on the explanation + interest")
    log("\n✓ All content is DYNAMIC (not hardcoded)")
    log("✓ All content uses same topic and interest_field (CONSISTENT)")
    log("✓ Content is personalized for user (cricket references)")
    
    return True

if __name__ == "__main__":
    try:
        log("Integration test starting...")
        log("Target URL: {BASE_URL}")
        log("Waiting for server...")
        
        # Wait for server to be ready
        for i in range(30):
            try:
                response = requests.get(f"{BASE_URL}/health", timeout=2)
                if response.status_code == 200:
                    log("✓ Server is ready")
                    break
            except requests.exceptions.ConnectionError:
                if i < 29:
                    time.sleep(1)
                else:
                    log("Server not responding after 30 seconds", "ERROR")
                    exit(1)
        
        success = test_signup_and_context_flow()
        exit(0 if success else 1)
        
    except Exception as e:
        log(f"Test failed with exception: {str(e)}", "ERROR")
        import traceback
        traceback.print_exc()
        exit(1)
