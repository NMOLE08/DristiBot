#!/usr/bin/env python3
"""
Test script for Drishtikosh Image Generation with Vertex AI Imagen
"""
import requests
import json
import time
import os

BASE_URL = "http://localhost:8000"

def test_image_generation():
    """Test image generation endpoint"""
    print("\n🔍 Testing Image Generation with Imagen...")
    
    # 1. Register a user (to get ID)
    user_data = {
        "email": f"test_img_{int(time.time())}@test.com",
        "password": "test123",
        "name": "Image Test User",
        "mode": "adhd",
        "preferred_language": "en",
        "interest_field": "space",
        "accessibility_prefs": {"short_answers": True}
    }
    
    print("Registering user...")
    reg_response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    if reg_response.status_code != 200:
        print(f"❌ Registration failed: {reg_response.text}")
        return
        
    user_id = reg_response.json()['user_id']
    print(f"User ID: {user_id}")
    
    # 2. Start session
    print("Starting session...")
    sess_response = requests.post(f"{BASE_URL}/session/start", json={"user_id": user_id})
    if sess_response.status_code != 200:
        print(f"❌ Session start failed: {sess_response.text}")
        return
        
    print(f"Session response: {sess_response.json()}")
    session_id = sess_response.json()['id']
    
    # 3. Request Image Generation
    topic = "black hole accretion disk"
    print(f"Requesting image for topic: '{topic}'...")
    
    payload = {
        "user_id": user_id,
        "session_id": session_id,
        "topic": topic,
        "description": "A swirling disk of glowing gas falling into a black hole",
        "language": "en",
        "interest_field": "space"
    }
    
    # Increased timeout for image generation
    try:
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/brain/image",
            json=payload,
            timeout=60
        )
        duration = time.time() - start_time
        
        print(f"Status: {response.status_code}")
        print(f"Time taken: {duration:.2f}s")
        
        if response.status_code == 200:
            data = response.json()
            print("\n✅ Image Generation Successful!")
            print(f"Topic: {data['topic']}")
            print(f"Prompt generated: {data['image_prompt'][:100]}...")
            print(f"Image URL: {data['image_url']}")
            
            if data['image_url']:
                print(f"\nVerifying image file exists...")
                # Check if we can fetch the image
                img_url = f"{BASE_URL}{data['image_url']}"
                img_response = requests.get(img_url)
                if img_response.status_code == 200:
                    print(f"✅ Image accessible at {img_url}")
                    print(f"Size: {len(img_response.content)} bytes")
                else:
                    print(f"❌ Could not access generated image at {img_url}")
            else:
                print("⚠️ No image URL returned (Stub mode?)")
                
        else:
            print(f"❌ Image generation failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error during request: {e}")

if __name__ == "__main__":
    test_image_generation()
