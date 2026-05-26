#!/usr/bin/env python3
"""
WhatsApp Voice Note Auto-Transcriber
Monitors ~/.hermes/audio_cache/ for new .ogg files and transcribes them.

Output: transcription saved alongside the audio file as .txt
Also writes a JSON event that the gateway can pick up.
"""

import os
import sys
import time
import json
import hashlib
from pathlib import Path
from datetime import datetime

AUDIO_DIR = os.path.expanduser("~/.hermes/audio_cache")
TRANSCRIPT_DIR = os.path.join(AUDIO_DIR, "transcripts")
PROCESSED_FILE = os.path.join(AUDIO_DIR, ".processed.json")
MODEL_SIZE = "base"  # base = good balance for multilingual
BEAM_SIZE = 5

def get_file_hash(filepath):
    """Simple hash of file size + mtime to track processed files."""
    stat = os.stat(filepath)
    return f"{stat.st_size}_{stat.st_mtime}"

def load_processed():
    if os.path.exists(PROCESSED_FILE):
        try:
            with open(PROCESSED_FILE) as f:
                return json.load(f)
        except:
            pass
    return {}

def save_processed(data):
    os.makedirs(os.path.dirname(PROCESSED_FILE), exist_ok=True)
    with open(PROCESSED_FILE, "w") as f:
        json.dump(data, f)

def transcribe_audio(filepath):
    """Transcribe using faster-whisper."""
    from faster_whisper import WhisperModel
    
    model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
    segments, info = model.transcribe(filepath, beam_size=BEAM_SIZE)
    text = " ".join([s.text for s in segments])
    
    return {
        "text": text,
        "language": info.language,
        "language_probability": info.language_probability,
        "duration": info.duration,
        "model": MODEL_SIZE,
        "timestamp": datetime.now().isoformat(),
    }

def main():
    os.makedirs(TRANSCRIPT_DIR, exist_ok=True)
    processed = load_processed()
    
    print(f"🔊 Voice transcription active — watching {AUDIO_DIR}")
    print(f"   Model: {MODEL_SIZE}, beam={BEAM_SIZE}")
    
    # Load model once
    from faster_whisper import WhisperModel
    model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
    
    while True:
        try:
            if not os.path.isdir(AUDIO_DIR):
                time.sleep(5)
                continue
            
            for filename in sorted(os.listdir(AUDIO_DIR)):
                if not filename.endswith('.ogg'):
                    continue
                if filename.startswith('aud_') is False:
                    continue
                
                filepath = os.path.join(AUDIO_DIR, filename)
                file_hash = get_file_hash(filepath)
                
                # Skip already processed
                if filename in processed and processed[filename] == file_hash:
                    continue
                
                # Skip files less than 2 seconds old (still being written)
                if time.time() - os.path.getmtime(filepath) < 2:
                    continue
                
                print(f"\n📢 New voice note: {filename} ({os.path.getsize(filepath):,} bytes)")
                
                try:
                    segments, info = model.transcribe(filepath, beam_size=BEAM_SIZE)
                    text = " ".join([s.text for s in segments])
                    
                    result = {
                        "text": text.strip(),
                        "language": info.language,
                        "language_probability": round(info.language_probability, 3),
                        "duration_seconds": round(info.duration, 1),
                        "model": MODEL_SIZE,
                        "transcribed_at": datetime.now().isoformat(),
                        "audio_file": filename,
                    }
                    
                    # Save transcript as .txt next to audio
                    txt_path = os.path.join(AUDIO_DIR, filename.replace('.ogg', '.txt'))
                    with open(txt_path, 'w') as f:
                        f.write(text.strip())
                    
                    # Save JSON result
                    json_path = os.path.join(TRANSCRIPT_DIR, filename.replace('.ogg', '.json'))
                    with open(json_path, 'w') as f:
                        json.dump(result, f, indent=2, ensure_ascii=False)
                    
                    # Mark as processed
                    processed[filename] = file_hash
                    save_processed(processed)
                    
                    preview = text[:100] + ("..." if len(text) > 100 else "")
                    print(f"   🗣 [{info.language} {info.language_probability:.0%}] {preview}")
                    
                except Exception as e:
                    print(f"   ❌ Transcription failed: {e}")
                    processed[filename] = file_hash
                    save_processed(processed)
            
            time.sleep(3)
            
        except KeyboardInterrupt:
            print("\n👋 Voice transcription stopped.")
            break
        except Exception as e:
            print(f"⚠️ Watcher error: {e}")
            time.sleep(10)

if __name__ == "__main__":
    main()
