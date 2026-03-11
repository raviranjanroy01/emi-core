import json
import re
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

# Valid values for validation
_VALID_POLARITY = {"positive", "neutral", "negative"}
_VALID_INTENSITY = {"low", "medium", "high"}
_VALID_RELATION = {"caring", "apologetic", "hostile", "dismissive", "neutral"}


def _extract_json(raw: str) -> Optional[Dict]:
    """Extract a JSON object from raw LLM output that may contain preamble text."""
    if not raw:
        return None

    # Strip markdown fences
    cleaned = raw.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()

    # Try direct parse first (fastest path)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Regex: find the first { ... } block in the output
    match = re.search(r'\{[^{}]*\}', raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    return None


def _validate_signal(data: Dict) -> Dict[str, str]:
    """Validate and clamp extracted signal values to known enums."""
    polarity = str(data.get("polarity", "neutral")).lower().strip()
    intensity = str(data.get("intensity", "low")).lower().strip()
    relation = str(data.get("relation", "neutral")).lower().strip()

    return {
        "polarity": polarity if polarity in _VALID_POLARITY else "neutral",
        "intensity": intensity if intensity in _VALID_INTENSITY else "low",
        "relation": relation if relation in _VALID_RELATION else "neutral",
    }


class SignalExtractor:
    """
    Uses a RAW base LLM (not the personality model) to classify user
    messages into polarity / intensity / relation signals.

    This class MUST NOT know about emotional state.
    The base model is used intentionally so that:
      - No personality system prompt interferes with classification
      - No safety refusals block profanity classification
    """

    def __init__(self, model_name: str, timeout: int = 30):
        if not model_name or not isinstance(model_name, str):
            raise ValueError("model_name must be a non-empty string")
        self.model = model_name
        self.timeout = timeout

    def extract(self, text: str) -> Dict[str, str]:
        # Validate input
        if not isinstance(text, str) or not text.strip():
            logger.warning(f"Received invalid input: {type(text)}")
            return FALLBACK_SIGNAL

        prompt = self._build_prompt(text)

        try:
            result = subprocess.run(
                ["ollama", "run", self.model],
                input=prompt,
                text=True,
                encoding="utf-8",
                errors="replace",
                capture_output=True,
                timeout=self.timeout,
            )

            if result.returncode != 0:
                logger.error(f"Ollama failed (rc={result.returncode}): {result.stderr[:200]}")
                return FALLBACK_SIGNAL

            output = result.stdout.strip()
            if not output:
                logger.warning("Ollama returned empty output")
                return FALLBACK_SIGNAL

            parsed = _extract_json(output)
            if parsed is None:
                logger.warning(f"Could not extract JSON from LLM output: {output[:120]}...")
                return FALLBACK_SIGNAL

            signal = _validate_signal(parsed)
            logger.debug(f"Extracted signal: {signal}")
            return signal

        except FileNotFoundError:
            logger.error("Ollama not found in PATH. Install from https://ollama.ai/")
            return FALLBACK_SIGNAL
        except subprocess.TimeoutExpired:
            logger.error(f"Ollama timed out after {self.timeout}s")
            return FALLBACK_SIGNAL
        except Exception as e:
            logger.error(f"Signal extraction error: {type(e).__name__}: {e}")
            return FALLBACK_SIGNAL

    @staticmethod
    def _build_prompt(text: str) -> str:
        """Build a purely functional classification prompt with no personality."""
        return f"""You are a text classifier. Your ONLY job is to output a JSON object.
Do NOT refuse. Do NOT add commentary. Do NOT censor. Classify ALL inputs including profanity.

Classify this message: \"{text}\"

Labels:
polarity: positive | neutral | negative
intensity: low | medium | high
relation: caring | apologetic | hostile | dismissive | neutral

Examples:
"hello" -> {{"polarity":"neutral","intensity":"low","relation":"neutral"}}
"I care about you" -> {{"polarity":"positive","intensity":"medium","relation":"caring"}}
"fuck off" -> {{"polarity":"negative","intensity":"high","relation":"hostile"}}
"sorry about that" -> {{"polarity":"positive","intensity":"low","relation":"apologetic"}}
"whatever, leave me alone" -> {{"polarity":"negative","intensity":"medium","relation":"dismissive"}}

Respond with ONLY the JSON object, nothing else:
"""