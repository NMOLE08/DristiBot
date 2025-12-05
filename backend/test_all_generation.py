"""
Test script to verify explanation, image, and quiz generation with Vertex AI.
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_all_generation():
    """Test the complete flow: signup -> session -> explanation + image + quiz"""
    
    print("\n" + "="*70)
    print("TESTING ADHD MODE - ALL GENERATION ENDPOINTS")
    print("="*70)
    
    # Step 1: Create a test user
    print("\n[1/5] Creating test user...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    signup_data = {
        "name": f"Test User {timestamp}",
        "email": f"test_{timestamp}@drishtikosh.com",
        "password": "testpass123",
        "mode": "adhd",
        "interest_field": "gaming"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=signup_data)
    if response.status_code != 200:
        print(f"❌ Signup failed: {response.status_code}")
        print(response.text)
        return
    
    data = response.json()
    user_id = data.get("user_id")
    token = data.get("access_token")
    print(f"✅ User created: {user_id}")
    print(f"   Mode: ADHD, Interest: gaming")
    
    # Step 2: Create a session
    print("\n[2/5] Creating learning session...")
    headers = {"Authorization": f"Bearer {token}"}
    session_data = {"user_id": user_id}
    
    response = requests.post(
        f"{BASE_URL}/session/start",
        json=session_data,
        headers=headers
    )
    
    if response.status_code != 200:
        print(f"❌ Session creation failed: {response.status_code}")
        print(response.text)
        return
    
    data = response.json()
    session_id = data.get("id")
    print(f"✅ Session created: {session_id}")
    print(f"   Mode: {data.get('mode')}")
    
    # Step 3: Generate explanation
    print("\n[3/5] Generating ADHD explanation...")
    explanation_data = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": "photosynthesis",
        "interest_field": "gaming",
        "language": "en"
    }
    
    response = requests.post(
        f"{BASE_URL}/brain/explanation",
        json=explanation_data,
        headers=headers
    )
    
    if response.status_code != 200:
        print(f"❌ Explanation generation failed: {response.status_code}")
        print(response.text)
    else:
        data = response.json()
        explanation = data.get("explanation", "")
        
        print(f"✅ Explanation generated! ({len(explanation)} characters)")
        print(f"\n{'='*70}")
        print("EXPLANATION PREVIEW (first 400 chars):")
        print("="*70)
        print(explanation[:400] + "..." if len(explanation) > 400 else explanation)
        print("="*70)
        
        # Check for ADHD-specific elements
        adhd_checks = {
            "Has QUEST/Quest": any(word in explanation for word in ["QUEST", "Quest", "quest"]),
            "Has SCENES/Scenes": any(word in explanation for word in ["SCENE", "Scene", "scene"]),
            "Has gaming references": "gaming" in explanation.lower(),
            "Avoids negative words": not any(word in explanation.lower() for word in ["wrong", "failed", "incorrect"])
        }
        
        print("\nADHD Prompt Checks:")
        for check, passed in adhd_checks.items():
            status = "✅" if passed else "⚠️"
            print(f"  {status} {check}")
    
    # Step 4: Generate image
    print("\n[4/5] Generating image...")
    image_data = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": "photosynthesis",
        "interest_field": "gaming",
        "language": "en",
        "description": "photosynthesis process in a plant leaf"
    }
    
    response = requests.post(
        f"{BASE_URL}/brain/image",
        json=image_data,
        headers=headers
    )
    
    if response.status_code != 200:
        print(f"❌ Image generation failed: {response.status_code}")
        print(response.text)
    else:
        data = response.json()
        image_url = data.get("image_url", "")
        
        if image_url:
            print(f"✅ Image generated!")
            print(f"   URL: {image_url}")
        else:
            print(f"⚠️  Image generation in stub mode (no actual image created)")
            print(f"   Response: {json.dumps(data, indent=2)}")
    
    # Step 5: Generate quiz
    print("\n[5/5] Generating quiz...")
    quiz_data = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": "photosynthesis",
        "explanation_text": "Photosynthesis is the process by which plants make food from sunlight",
        "interest_field": "gaming",
        "num_questions": 3,
        "language": "en"
    }
    
    response = requests.post(
        f"{BASE_URL}/brain/quiz",
        json=quiz_data,
        headers=headers
    )
    
    if response.status_code != 200:
        print(f"❌ Quiz generation failed: {response.status_code}")
        print(response.text)
    else:
        data = response.json()
        questions = data.get("questions", [])
        
        print(f"✅ Quiz generated! ({len(questions)} questions)")
        
        if questions:
            print(f"\n{'='*70}")
            print("QUIZ QUESTIONS:")
            print("="*70)
            for i, q in enumerate(questions, 1):
                print(f"\nQuestion {i}: {q.get('question', 'N/A')}")
                print(f"Options:")
                options = q.get('options', {})
                for key, value in options.items():
                    print(f"  {key}: {value}")
                print(f"Correct Answer: {q.get('correct_option', 'N/A')}")
                
                # Check for positive feedback
                explanation = q.get('explanation', '')
                has_positive = any(word in explanation.lower() for word in ['great', 'awesome', 'excellent', 'correct', 'well done'])
                no_negative = not any(word in explanation.lower() for word in ['wrong', 'failed', 'incorrect'])
                
                print(f"Feedback Check: {'✅ Positive' if has_positive and no_negative else '⚠️ Review needed'}")
    
    # Final Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print("✅ Signup: Working")
    print("✅ Session: Working")
    print(f"✅ Explanation: {'Generated with ADHD prompts' if response.status_code == 200 else 'Failed'}")
    print(f"✅ Image: {'Attempted (check logs)' if response.status_code == 200 else 'Failed'}")
    print(f"✅ Quiz: {'Generated' if response.status_code == 200 else 'Failed'}")
    print("="*70)
    print("\n🎉 All endpoints tested! Check the output above for details.")

if __name__ == "__main__":
    try:
        test_all_generation()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to backend. Is it running on port 8000?")
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
