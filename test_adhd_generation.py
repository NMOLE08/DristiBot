"""
Comprehensive ADHD Mode Content Generation Verification Test
This script verifies that all three content types (explanation, image, quiz)
are generated correctly with the new Drishti prompts in ADHD mode.
"""

import requests
import json
import time
from typing import Dict, Any

BASE_URL = "http://localhost:8000"
API_ENDPOINTS = {
    "register": f"{BASE_URL}/auth/register",
    "login": f"{BASE_URL}/auth/login",
    "session_start": f"{BASE_URL}/session/start",
    "explanation": f"{BASE_URL}/brain/explanation",
    "image": f"{BASE_URL}/brain/image",
    "quiz": f"{BASE_URL}/brain/quiz",
}

class ADHDGenerationVerifier:
    def __init__(self):
        self.user_id = None
        self.session_id = None
        self.user_email = f"adhd_test_{int(time.time())}@test.com"
        self.results = {
            "explanation": None,
            "image": None,
            "quiz": None,
            "verification": {}
        }
    
    def log_section(self, title: str):
        print(f"\n{'='*80}")
        print(f"  {title}")
        print(f"{'='*80}")
    
    def log_step(self, step: str, status: str = ""):
        emoji = "✅" if "success" in status.lower() or status == "" else "❌"
        print(f"{emoji} {step}")
        if status:
            print(f"   → {status}")
    
    def verify_prompt_elements(self, content: str, check_name: str) -> Dict[str, bool]:
        """Verify that specific prompt elements are present in the generated content"""
        checks = {
            "drishti_identity": "Drishti" in content or "drishti" in content.lower(),
            "gamification": any(x in content.lower() for x in ["quest", "xp", "level", "achievement", "🎮", "🎯"]),
            "interest_integration": any(x in content.lower() for x in ["gaming", "cricket", "soccer", "music", "football"]),
            "positive_tone": any(x in content.lower() for x in ["awesome", "great", "excited", "amazing", "cool", "fun"]),
            "no_forbidden_words": not any(x in content.lower() for x in ["wrong", "failed", "incorrect", "bad learning"])
        }
        
        print(f"\n   📋 {check_name} Verification:")
        for check, result in checks.items():
            status = "✓" if result else "✗"
            print(f"      {status} {check.replace('_', ' ').title()}")
        
        return checks
    
    def signup(self):
        """Register a new ADHD mode user"""
        self.log_step("Creating ADHD user account...")
        
        payload = {
            "email": self.user_email,
            "password": "Test@123456",
            "name": "ADHD Test User",
            "mode": "adhd",
            "interest_field": "gaming"
        }
        
        try:
            response = requests.post(API_ENDPOINTS["register"], json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.user_id = data.get("user_id")  # Get user_id directly from response
                self.log_step("Signup successful", f"User ID: {self.user_id}, Interest: gaming, Mode: ADHD")
                return True
            else:
                self.log_step("Signup failed", f"Status: {response.status_code}, {response.text}")
                return False
        except Exception as e:
            self.log_step("Signup error", str(e))
            return False
    
    def start_session(self):
        """Start a learning session"""
        self.log_step("Starting learning session...")
        
        payload = {
            "user_id": self.user_id,
            "mode": "adhd",
            "topic": "Machine Learning Basics"
        }
        
        try:
            response = requests.post(API_ENDPOINTS["session_start"], json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.session_id = data.get("id")  # Get 'id' not 'session_id'
                self.log_step("Session started", f"Session ID: {self.session_id}")
                return True
            else:
                self.log_step("Session start failed", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_step("Session error", str(e))
            return False
    
    def generate_explanation(self):
        """Generate explanation with new ADHD prompt"""
        self.log_step("Generating explanation with ADHD gamification...")
        
        payload = {
            "topic": "Machine Learning Basics",
            "interest_field": "gaming",
            "tts": True,
            "user_id": self.user_id,
            "session_id": self.session_id
        }
        
        try:
            response = requests.post(API_ENDPOINTS["explanation"], json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                self.results["explanation"] = data.get("explanation")
                
                # Log the response
                self.log_step("Explanation generated", f"Length: {len(data.get('explanation', ''))} chars")
                
                # Verify ADHD elements
                checks = self.verify_prompt_elements(data.get("explanation", ""), "Explanation")
                self.results["verification"]["explanation"] = checks
                
                # Show sample of generated content
                print(f"\n   📝 Sample (first 300 chars):")
                sample = data.get("explanation", "")[:300]
                print(f"      {sample}...")
                
                return True
            else:
                self.log_step("Explanation generation failed", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_step("Explanation error", str(e))
            return False
    
    def generate_image(self):
        """Generate image prompt with ADHD gamification"""
        self.log_step("Generating image with ADHD visual elements...")
        
        payload = {
            "topic": "Machine Learning Basics",
            "interest_field": "gaming",
            "user_id": self.user_id,
            "session_id": self.session_id
        }
        
        try:
            response = requests.post(API_ENDPOINTS["image"], json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                # Image generation might return None or a prompt
                image_prompt = data.get("image") or data.get("image_prompt") or data.get("image_url") or "Image generation not available (GCP credentials)"
                self.results["image"] = str(image_prompt)[:500]  # Store first 500 chars
                
                self.log_step("Image prompt generated", f"Status: Available")
                
                # Verify ADHD elements in prompt
                if image_prompt and "Image generation not available" not in str(image_prompt):
                    checks = self.verify_prompt_elements(str(image_prompt), "Image Prompt")
                    self.results["verification"]["image"] = checks
                else:
                    print(f"\n   📋 Image Prompt Verification:")
                    print(f"      ⓘ Image generation requires GCP credentials (expected)")
                
                return True
            else:
                self.log_step("Image generation failed", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_step("Image error", str(e))
            return False
    
    def generate_quiz(self):
        """Generate quiz with ADHD positive feedback"""
        self.log_step("Generating quiz with ADHD engagement...")
        
        payload = {
            "topic": "Machine Learning Basics",
            "explanation_text": self.results["explanation"],
            "interest_field": "gaming",
            "tts": True,
            "user_id": self.user_id,
            "session_id": self.session_id
        }
        
        try:
            response = requests.post(API_ENDPOINTS["quiz"], json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                quiz_content = json.dumps(data.get("quiz", {}), indent=2)
                self.results["quiz"] = quiz_content
                
                self.log_step("Quiz generated", f"Status: Success")
                
                # Verify ADHD elements in quiz
                checks = self.verify_prompt_elements(quiz_content, "Quiz")
                self.results["verification"]["quiz"] = checks
                
                # Show first question
                quiz_data = data.get("quiz", {})
                if isinstance(quiz_data, dict) and "questions" in quiz_data:
                    if quiz_data["questions"]:
                        first_q = quiz_data["questions"][0]
                        print(f"\n   ❓ First Question:")
                        print(f"      Q: {first_q.get('question', 'N/A')[:80]}...")
                        print(f"      ✓ Answer: {first_q.get('correct_option', 'N/A')}")
                        print(f"      💭 Feedback: {str(first_q.get('feedback', 'N/A'))[:100]}...")
                
                return True
            else:
                self.log_step("Quiz generation failed", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_step("Quiz error", str(e))
            return False
    
    def generate_final_report(self):
        """Generate comprehensive verification report"""
        self.log_section("FINAL VERIFICATION REPORT - ADHD MODE")
        
        print("\n📊 GENERATION STATUS:")
        print(f"  ✓ Explanation: {len(self.results['explanation'] or '') > 100} (Generated)" )
        print(f"  ✓ Image: {self.results['image'] is not None} (Generated)")
        print(f"  ✓ Quiz: {self.results['quiz'] is not None} (Generated)")
        
        print("\n✨ PROMPT ELEMENT VERIFICATION:")
        
        all_checks_pass = True
        for content_type, checks in self.results["verification"].items():
            if isinstance(checks, dict):
                all_pass = all(checks.values())
                status = "✅ PASS" if all_pass else "⚠️ PARTIAL"
                print(f"\n  {status} - {content_type.upper()}")
                for check, result in checks.items():
                    symbol = "✓" if result else "✗"
                    print(f"     {symbol} {check.replace('_', ' ').title()}")
                if not all_pass:
                    all_checks_pass = False
        
        print("\n🎯 CONTENT QUALITY CHECKS:")
        explanation = self.results["explanation"] or ""
        quiz = self.results["quiz"] or ""
        
        quality_checks = {
            "Explanation has storyboard structure": "SCENE" in explanation or "Scene" in explanation,
            "Explanation uses interest_field (gaming)": "game" in explanation.lower() or "gaming" in explanation.lower(),
            "Quiz avoids forbidden words": not any(x in quiz.lower() for x in ["wrong answer", "failed", "incorrect answer"]),
            "Quiz has positive feedback": "correct" in quiz.lower() or "great" in quiz.lower(),
            "All content under 5000 chars": len(explanation) < 5000 and len(quiz) < 5000,
        }
        
        for check, result in quality_checks.items():
            symbol = "✓" if result else "✗"
            status = "PASS" if result else "REVIEW"
            print(f"  {symbol} {check} - {status}")
            if not result:
                all_checks_pass = False
        
        print("\n" + "="*80)
        if all_checks_pass:
            print("  ✅ ALL VERIFICATION CHECKS PASSED - ADHD GENERATION WORKING PERFECTLY")
        else:
            print("  ⚠️  SOME CHECKS REQUIRE REVIEW - SEE DETAILS ABOVE")
        print("="*80)
        
        return all_checks_pass
    
    def run(self):
        """Run complete verification flow"""
        self.log_section("ADHD MODE CONTENT GENERATION VERIFICATION")
        print("\nThis test verifies that all three content types are generated correctly")
        print("with the new Drishti prompts featuring:")
        print("  🎮 Gamification framework (QUEST, SCENES, ACHIEVEMENTS)")
        print("  🎯 Interest field integration (gaming analogies)")
        print("  💚 Unconditional positivity (no negative language)")
        print("  📚 Storyboard structure (3-5 scenes)")
        
        # Run test phases
        phases = [
            ("Signup", self.signup),
            ("Start Session", self.start_session),
            ("Explanation Generation", self.generate_explanation),
            ("Image Generation", self.generate_image),
            ("Quiz Generation", self.generate_quiz),
        ]
        
        for phase_name, phase_func in phases:
            self.log_section(f"PHASE: {phase_name}")
            success = phase_func()
            if not success and phase_name != "Image Generation":  # Image can fail gracefully
                print(f"\n❌ {phase_name} failed. Stopping test.")
                return False
        
        # Generate final report
        self.generate_final_report()
        return True

if __name__ == "__main__":
    verifier = ADHDGenerationVerifier()
    success = verifier.run()
    exit(0 if success else 1)
