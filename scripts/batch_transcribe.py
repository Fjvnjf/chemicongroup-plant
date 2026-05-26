#!/usr/bin/env python3
"""Transcribe all unprocessed voice notes using faster-whisper"""
import os
import sys
from faster_whisper import WhisperModel

AUDIO_DIR = os.path.expanduser("~/.hermes/audio_cache")
OLD_PROCESSED = "aud_7c90a0674df9.ogg"

# Get all ogg files sorted by modification time (newest first)
files = sorted(
    [f for f in os.listdir(AUDIO_DIR) if f.endswith('.ogg')],
    key=lambda f: os.path.getmtime(os.path.join(AUDIO_DIR, f)),
    reverse=True
)

# Filter to unprocessed
new_files = [f for f in files if f != OLD_PROCESSED]

print(f"Found {len(new_files)} unprocessed voice notes")
print("=" * 60)

model = WhisperModel("base", device="cpu", compute_type="int8")

for fname in new_files:
    fpath = os.path.join(AUDIO_DIR, fname)
    fsize = os.path.getsize(fpath)
    print(f"\n--- {fname} ({fsize/1024:.1f} KB) ---")

    segments, info = model.transcribe(fpath, language="bn")
    print(f"Detected language: {info.language} (prob: {info.language_probability:.2f})")

    text = ""
    for seg in segments:
        text += seg.text + " "
        print(f"  [{seg.start:.1f}s -> {seg.end:.1f}s] {seg.text}")

    print(f"\nFULL: {text.strip()}")
    print(f"DURATION: {info.duration:.1f}s")
