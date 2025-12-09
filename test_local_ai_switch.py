import asyncio
import os
import sys

# Add backend directory to path
sys.path.append(os.path.join(os.getcwd(), "backend"))

from app.services.llm_service import LLMService
from app.services.tts_service import TTSService

async def test_local_ai():
    print("🧪 Testing Local AI Services...")
    
    # Test LLM (Ollama)
    print("\n--- Testing LLM (Ollama: llama3:8b) ---")
    llm = LLMService()
    if llm.enabled:
        print("✅ LLM Service Initialized")
        try:
            explanation = await llm.generate_explanation("Photosynthesis", mode="adhd")
            print(f"📝 Explanation generated ({len(explanation)} chars):")
            print(explanation[:100] + "...")
            if len(explanation) > 0:
                print("✅ LLM Generation Success")
            else:
                print("❌ LLM Generation Failed (Empty response)")
        except Exception as e:
            print(f"❌ LLM Generation Error: {e}")
    else:
        print("❌ LLM Service Disabled (Ollama not running or model not found?)")

    # Test TTS (MMS-TTS)
    print("\n--- Testing TTS (MMS-TTS: Hindi) ---")
    tts = TTSService()
    if tts.enabled:
        print("✅ TTS Service Initialized")
        try:
            # Test text: "Hello, how are you?" in Hindi
            text = "नमस्ते, आप कैसे हैं?"
            audio_path = await tts.synthesize_speech(text)
            print(f"🔊 Audio generated at: {audio_path}")
            
            # Verify file exists
            full_path = os.path.join("backend", audio_path.lstrip("/"))
            if os.path.exists(full_path) and os.path.getsize(full_path) > 0:
                print(f"✅ TTS File Verification Success (Size: {os.path.getsize(full_path)} bytes)")
            else:
                print(f"❌ TTS File Verification Failed (File not found or empty: {full_path})")
        except Exception as e:
            print(f"❌ TTS Synthesis Error: {e}")
    else:
        print("❌ TTS Service Disabled (Model load failed?)")

if __name__ == "__main__":
    asyncio.run(test_local_ai())
