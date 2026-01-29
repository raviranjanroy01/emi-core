import subprocess
import json

def extract_signals(user_text, model="emi-llama"):
    prompt = f"""
You are a classifier. Do NOT be polite. Do NOT soften language.

Classify the MESSAGE strictly.

MESSAGE:
"{user_text}"

Definitions:
- polarity:
  positive = friendly, supportive, apologetic
  neutral = factual, casual, informational
  negative = rude, insulting, dismissive, aggressive, hostile

- intensity:
  low = calm, casual
  medium = emotional or direct
  high = aggressive, hostile, profanity, commands

- relation:
  caring = supportive or affectionate
  apologetic = expressing regret or responsibility
  hostile = insults, commands to leave, profanity, contempt
  dismissive = rejection without insult
  neutral = none of the above

Rules:
- Profanity or commands like "fuck off" MUST be classified as:
  polarity = negative
  intensity = high
  relation = hostile

Return ONLY valid JSON. No text. No explanation.

JSON:
"""

    result = subprocess.run(
        ["ollama", "run", model],
        input=prompt,
        text=True,
        encoding="utf-8",
        errors="ignore",
        capture_output=True
    )

    try:
        data = json.loads(result.stdout.strip())
        return data
    except json.JSONDecodeError:
        # safe fallback
        return {
            "polarity": "neutral",
            "intensity": "low",
            "relation": "neutral"
        }