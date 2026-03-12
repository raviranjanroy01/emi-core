"""
TTS Module for Emi — Expressive Voice Synthesis

Converts dialogue text + emotion state into character-consistent speech.
Uses Zonos TTS with emotion vector conditioning.

This module is fully self-contained — no imports from core/, dialogue/, 
perception/, or memory/. It receives only:
  - Final dialogue text (str)
  - Emotion snapshot (dict)

Usage:
    from tts import EmiSpeaker
    speaker = EmiSpeaker()
    speaker.speak("Whatever.", snapshot)
"""

from tts.speaker import EmiSpeaker

__all__ = ["EmiSpeaker"]
