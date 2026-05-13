"""
test_voice.py – Run standalone to verify TTS engines work.

Usage:
    cd backend
    python test_voice.py
    python test_voice.py --engine coqui
    python test_voice.py --text "Rahul is now available."
"""
import asyncio
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--engine", default=None, help="kokoro | coqui")
parser.add_argument("--text",   default=None, help="Custom text to speak")
args = parser.parse_args()

PHRASES = [
    "Welcome back, Rahul.",
    "Arjun, please proceed to Priya.",
    "Welcome. Let's get you registered.",
    "Rahul is now available.",
    "Priya is currently serving a customer.",
]

async def main():
    from services.voice_service import speak
    phrases = [args.text] if args.text else PHRASES
    for phrase in phrases:
        print(f"Speaking: {phrase}")
        await speak(phrase, engine=args.engine)
        await asyncio.sleep(0.5)

asyncio.run(main())
