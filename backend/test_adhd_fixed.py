"""
Test script to verify ADHD mode explanation generation with fixed credentials.
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_adhd_explanation():
    """Test the complete flow: signup -> session -> explanation"""
    
    print("\n" + "="*60)
    print("TESTING ADHD MODE EXPLANATION GENERATION")
    print("="*60)
    
    # Step 1: Create a test user
    print("\n[1/3] Creating test user...")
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
    print(f"   Mode: {data.get('mode')}")
    
    # Step 2: Create a session
    print("\n[2/3] Creating learning session...")
    headers = {"Authorization": f"Bearer {token}"}
    session_data = {"topic": "quantum computing"}
    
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
    print(f"   Topic: {data.get('topic')}")
    
    # Step 3: Generate explanation
    print("\n[3/3] Generating ADHD explanation...")
    explanation_data = {
        "session_id": session_id,
        "query": "Explain quantum superposition in simple terms"
    }
    
    response = requests.post(
        f"{BASE_URL}/brain/explanation",
        json=explanation_data,
        headers=headers
    )
    
    if response.status_code != 200:
        print(f"❌ Explanation generation failed: {response.status_code}")
        print(response.text)
        return
    
    data = response.json()
    explanation = data.get("explanation", "")
    
    print(f"✅ Explanation generated!")
    print(f"\n{'='*60}")
    print("GENERATED EXPLANATION:")
    print("="*60)
    print(explanation[:500] + "..." if len(explanation) > 500 else explanation)
    print("="*60)
    
    # Check for ADHD-specific elements
    print("\n" + "="*60)
    print("VERIFICATION CHECKLIST:")
    print("="*60)
    
    checks = {
        "Has QUEST system": any(keyword in explanation for keyword in ["QUEST", "Quest", "quest"]),
        "Has SCENES": any(keyword in explanation for keyword in ["SCENE", "Scene", "scene"]),
        "Has gaming references": "gaming" in explanation.lower(),
        "Has achievements/badges": any(keyword in explanation.lower() for keyword in ["achievement", "badge", "xp", "points"]),
        "Avoids negative words": not any(word in explanation.lower() for word in ["wrong", "failed", "incorrect", "bad"])
    }
    
    for check, passed in checks.items():
        status = "✅" if passed else "⚠️"
        print(f"{status} {check}")
    
    all_passed = all(checks.values())
    print("\n" + "="*60)
    if all_passed:
        print("🎉 ALL CHECKS PASSED! ADHD prompts are working correctly!")
    else:
        print("⚠️ Some checks failed, but content was generated.")
    print("="*60)

if __name__ == "__main__":
    try:
        test_adhd_explanation()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to backend. Is it running on port 8000?")
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
