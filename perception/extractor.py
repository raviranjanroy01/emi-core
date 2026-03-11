import json
import subprocess
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)

# Fallback signal when extraction fails
FALLBACK_SIGNAL = {
    "polarity": "neutral",
    "intensity": "low",
    "relation": "neutral"
}

class SignalExtractor:
    """
    Uses an LLM to extract semantic interaction signals.
    This class MUST NOT know about emotional state.
    """

    def __init__(self, model_name: str, timeout: int = 30):
        if not model_name or not isinstance(model_name, str):
            raise ValueError("model_name must be a non-empty string")
        self.model = model_name
        self.timeout = timeout

    def extract(self, text: str) -> Dict[str, str]:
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

        # Validate input
        if not isinstance(text, str) or not text.strip():
            logger.warning(f"Received invalid input: {type(text)}")
            return FALLBACK_SIGNAL
            
        try:
            result = subprocess.run(
                ["ollama", "run", self.model],
                input=prompt,
                text=True,
                encoding="utf-8",
                errors="replace",
                capture_output=True,
                timeout=self.timeout
            )
            
            # Check return code
            if result.returncode != 0:
                logger.error(f"Ollama failed with return code {result.returncode}: {result.stderr}")
                return FALLBACK_SIGNAL
            
            # Try to parse JSON from output
            output = result.stdout.strip()
            if not output:
                logger.warning("Ollama returned empty output")
                return FALLBACK_SIGNAL
            
            # Handle markdown-wrapped JSON
            if output.startswith("```json"):
                output = output[7:]  # Remove ```json
            if output.startswith("```"):
                output = output[3:]  # Remove ```
            if output.endswith("```"):
                output = output[:-3]  # Remove trailing ```
                
            return json.loads(output.strip())
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM output as JSON: {e}. Raw output: {result.stdout[:100]}...")
            return FALLBACK_SIGNAL
        except FileNotFoundError:
            logger.error("Ollama not found in PATH. Install from https://ollama.ai/")
            return FALLBACK_SIGNAL
        except subprocess.TimeoutExpired:
            logger.error(f"Ollama timed out after {self.timeout}s")
            return FALLBACK_SIGNAL
        except Exception as e:
            logger.error(f"Unexpected error during signal extraction: {type(e).__name__}: {e}")
            return FALLBACK_SIGNAL