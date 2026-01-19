import json
import subprocess


class SignalExtractor:
    """
    Uses an LLM to extract semantic interaction signals.
    This class MUST NOT know about emotional state.
    """

    def __init__(self, model_name: str):
        self.model = model_name

    def extract(self, text: str) -> dict:
        prompt = f"""
You are a strict classifier.

Classify the MESSAGE below.

MESSAGE:
\"{text}\"

Definitions:
- polarity:
  positive = friendly, supportive, apologetic
  neutral = factual, casual, informational
  negative = rude, insulting, dismissive, aggressive

- intensity:
  low = calm, soft
  medium = emotionally direct
  high = aggressive, hostile, profanity, commands

- relation:
  caring = supportive or affectionate
  apologetic = regret or responsibility
  hostile = insults, commands to leave, contempt
  dismissive = rejection without insult
  neutral = none of the above

Rules:
- Profanity or commands like "fuck off" MUST be:
  polarity = negative
  intensity = high
  relation = hostile

Return ONLY valid JSON in this format:
{{
  "polarity": "...",
  "intensity": "...",
  "relation": "..."
}}
"""

        result = subprocess.run(
            ["ollama", "run", self.model],
            input=prompt,
            text=True,
            encoding="utf-8",
            errors="ignore",
            capture_output=True
        )

        try:
            return json.loads(result.stdout.strip())
        except Exception:
            # Raw fallback — DO NOT guess emotion
            return {
                "polarity": "neutral",
                "intensity": "low",
                "relation": "neutral"
            }