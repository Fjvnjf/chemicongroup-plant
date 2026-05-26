#!/usr/bin/env python3
"""
Smart Voice Transcriber — Calibrated for Bengali-English Code-Switching

Two-step pipeline:
1. Whisper (base, fast) → rough transcription (~3s)
2. DeepSeek (LLM) → calibrated correction using known patterns

This approach works because:
- Base whisper runs in ~3s on CPU (vs 60s+ for medium/large)
- DeepSeek understands Bengali-English code-switching natively
- We calibrate with ground truth examples for Chemicon-specific vocabulary

Ground truth calibration example:
  Input whisper:  "tiksthel kemi kel, sopna reer, gotu poshrede..."
  Actual speech:  "textile chemical er softner er goto bosor er requirement..."
  Pattern learned: whisper mangles English words phonetically in Bengali context
"""

import os
import sys
import json
import time
import urllib.request
from pathlib import Path
from datetime import datetime

# Configuration
AUDIO_DIR = os.path.expanduser("~/.hermes/audio_cache")
DEEPSEEK_KEY = os.environ.get("DEEPSEEK_API_KEY", "sk-74c8f426545d4e1494bf343d203379c8")
WHISPER_MODEL = "base"  # Fast on CPU

# Calibration examples (ground truth)
CALIBRATION_EXAMPLES = [
    {
        "whisper_raw": "tiksthel kemi kel, sopna reer, gotu poshrede reqorminta ama ke iqvula kormedi, pantu weiss.",
        "actual_mixed": "textile chemical er softner er goto bosor er requirement ta amake tabular form e din",
        "actual_english": "Give me last year's textile chemical softener requirement in tabular form",
        "patterns": {
            "tiksthel kemi kel": "textile chemical",
            "sopna reer": "softner er",
            "gotu poshrede": "goto bosor er",
            "reqorminta": "requirement",
            "iqvula kormedi": "tabular form e din",
            "pantu weiss": "tabular form e din",
        },
        "corrections": {
            "tubular": "tabular",  # Bengali accent: "tabular" sounds like "tubular"
        }
    },
    {
        "whisper_raw": "textile chemical softener here got the procedure requirement I am okay tubular form e din",
        "actual_mixed": "textile chemical softener er goto bosor er requirement ta amake tabular form e din",
        "actual_english": "Give me last year's textile chemical softener requirement in tabular form",
        "patterns": {
            "here got the procedure": "er goto bosor er",
            "I am okay": "amake",
            "tubular": "tabular",
        },
        "corrections": {
            "tubular": "tabular",
        }
    },
]

def transcribe_whisper(audio_path: str) -> dict:
    """Fast whisper transcription (base model, ~3s on CPU)."""
    from faster_whisper import WhisperModel
    
    model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio_path, beam_size=5, language=None,
        vad_filter=True,
        initial_prompt="textile chemical softener requirement supplier product specification",
    )
    text = " ".join([s.text for s in segments])
    
    return {
        "text": text.strip(),
        "language": info.language,
        "language_probability": round(info.language_probability, 3),
        "duration_seconds": round(info.duration, 1),
        "model": WHISPER_MODEL,
    }


def correct_with_deepseek(whisper_text: str, speaker_context: str = None) -> dict:
    """Use DeepSeek to correct whisper output for code-switching."""
    
    calibration_text = "\n".join([
        f"Whisper heard: \"{ex['whisper_raw']}\"\nActual speech: \"{ex['actual_mixed']}\"\nMeaning: \"{ex['actual_english']}\""
        for ex in CALIBRATION_EXAMPLES
    ])
    
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "system",
                "content": f"""You are a speech reconstruction expert for Bengali-English code-switching voice messages.

CRITICAL RULES:
1. The speaker mixes English and Bangla in the SAME sentence
2. English words should be written in LATIN script
3. Bangla words should be written in BANGLA script (Bangla script)
4. Whisper (speech-to-text) mangles code-switched speech into garbled phonetic text
5. Your job: look at the garbled whisper output and reconstruct what was ACTUALLY said

SPEAKER CONTEXT:
- Md Yeamin, owner of Chemicon Group (Bangladesh textile chemical manufacturer)
- Products: textile auxiliaries, softeners, pre-treatment, dyeing, finishing chemicals
- Common topics: suppliers, product requirements, specifications, sourcing, formulations, buyers
- Speech pattern: English nouns/technical terms + Bangla grammar particles (-er, -ta, -e, etc.)
- Common Bangla particles: "er" (of), "ta" (the), "ke" (to), "e" (in/on), "hobe" (will be), "din" (give)

CALIBRATION EXAMPLES (learn from these):
{calibration_text}

OUTPUT FORMAT (JSON only):
{{"reconstructed_mixed": "the mixed English-Bangla speech", "english_translation": "clean English translation"}}

Reconstruct the mixed speech: English words in Latin script, Bangla in Bangla script."""
            },
            {
                "role": "user",
                "content": f"Reconstruct this garbled whisper output from a Bengali-English code-switched voice message:\n\n\"{whisper_text}\"\n\nSpeaker: Md Yeamin, Chemicon Group owner. Topic likely: textile chemicals, softeners, requirements, suppliers, products."
            }
        ],
        "temperature": 0.1,
        "max_tokens": 300,
        "response_format": {"type": "json_object"},
    }
    
    req = urllib.request.Request(
        "https://api.deepseek.com/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {DEEPSEEK_KEY}",
        }
    )
    
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read())
        content = result["choices"][0]["message"]["content"]
        return json.loads(content)


def transcribe_full(audio_path: str) -> dict:
    """Full two-step pipeline: Whisper → DeepSeek correction."""
    
    print(f"  🎤 Whisper transcribing...")
    t0 = time.time()
    whisper_result = transcribe_whisper(audio_path)
    whisper_time = time.time() - t0
    print(f"     Whisper: {whisper_result['text'][:80]}... ({whisper_time:.1f}s)")
    
    print(f"  🧠 DeepSeek correcting...")
    t0 = time.time()
    deepseek_result = correct_with_deepseek(whisper_result["text"])
    deepseek_time = time.time() - t0
    print(f"     DeepSeek: {deepseek_result.get('reconstructed_mixed', '')[:80]}... ({deepseek_time:.1f}s)")
    
    return {
        "whisper_raw": whisper_result["text"],
        "whisper_language": whisper_result["language"],
        "whisper_confidence": whisper_result["language_probability"],
        "reconstructed_mixed": deepseek_result.get("reconstructed_mixed", ""),
        "english_translation": deepseek_result.get("english_translation", ""),
        "duration_seconds": whisper_result["duration_seconds"],
        "processing_time_seconds": round(whisper_time + deepseek_time, 1),
        "transcribed_at": datetime.now().isoformat(),
    }


# CLI
if __name__ == "__main__":
    audio_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    if audio_path:
        result = transcribe_full(audio_path)
        print(f"\n{'='*60}")
        print(f"  🗣 {result['reconstructed_mixed']}")
        print(f"  📝 {result['english_translation']}")
        print(f"  ⏱ {result['processing_time_seconds']}s total")
        print(f"{'='*60}")
    else:
        # Test with ground truth example
        print("Testing with calibration example...\n")
        audio_path = os.path.expanduser("~/.hermes/audio_cache/aud_7c90a0674df9.ogg")
        if os.path.exists(audio_path):
            result = transcribe_full(audio_path)
            print(f"\n=== RESULT ===")
            print(json.dumps(result, indent=2, ensure_ascii=False))
