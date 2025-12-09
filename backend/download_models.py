"""
Download MMS-TTS Hindi and Whisper Small models to local models directory.
"""

from huggingface_hub import snapshot_download
import os

models_dir = "/Users/adityajadhav/Drishti/DristiBot/backend/models"
os.makedirs(models_dir, exist_ok=True)

print("="*60)
print("Downloading Models for Drishtikosh")
print("="*60)

# Download MMS-TTS Hindi model
print("\n[1/2] Downloading MMS-TTS-HIN (Facebook's Multilingual TTS for Hindi)...")
print("This may take a few minutes depending on your connection...")
try:
    mms_path = snapshot_download(
        repo_id="facebook/mms-tts-hin",
        local_dir=os.path.join(models_dir, "mms-tts-hin"),
        local_dir_use_symlinks=False
    )
    print(f"✅ MMS-TTS-HIN downloaded to: {mms_path}")
except Exception as e:
    print(f"❌ Failed to download MMS-TTS-HIN: {e}")

# Download Whisper Small model
print("\n[2/2] Downloading Whisper Small (OpenAI's Speech Recognition)...")
print("This may take a few minutes depending on your connection...")
try:
    whisper_path = snapshot_download(
        repo_id="openai/whisper-small",
        local_dir=os.path.join(models_dir, "whisper-small"),
        local_dir_use_symlinks=False
    )
    print(f"✅ Whisper Small downloaded to: {whisper_path}")
except Exception as e:
    print(f"❌ Failed to download Whisper Small: {e}")

print("\n" + "="*60)
print("Model Download Complete!")
print("="*60)
print(f"\nModels are stored in: {models_dir}")
print("\nDirectory structure:")
print("  models/")
print("    ├── mms-tts-hin/")
print("    └── whisper-small/")
