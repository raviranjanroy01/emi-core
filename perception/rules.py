"""Deterministic signal correction rules.

After LLM extracts raw signals, these rules apply deterministic
corrections to ensure consistent, debuggable signal interpretation.

Rules enforce consistency:
- Apologies always shift polarity positively
- Hostility always triggers negative polarity and high intensity
- Contradictions are resolved by explicit priority
"""

from perception.signal_types import Signals


def apply_signal_rules(raw: dict) -> Signals:
    """
    Apply hard correction rules to raw LLM output.
    
    Ensures signal consistency regardless of LLM interpretation errors.
    Rules are applied in priority order.
    
    Args:
        raw: Raw signal dict from LLM with polarity, intensity, relation
        
    Returns:
        Corrected Signals object
    """
    # Extract with defaults
    polarity = raw.get("polarity", "neutral")
    intensity = raw.get("intensity", "low")
    relation = raw.get("relation", "neutral")

    # --- Rule 1: Apology overrides polarity to positive ---
    # Apology is inherently positive even if text seems negative
    if relation == "apologetic":
        polarity = "positive"

    # --- Rule 2: Hostility implies negative polarity ---
    # Hostile intent is always negative, regardless of LLM interpretation
    if relation == "hostile":
        polarity = "negative"

    # --- Rule 3: Hostile must be high intensity ---
    # Hostile communication is always intense by definition
    if relation == "hostile" and intensity != "high":
        intensity = "high"

    # --- Rule 4: Caring cannot be negative ---
    # Contradiction resolution: caring overrides negative polarity
    if relation == "caring" and polarity == "negative":
        polarity = "neutral"

    return Signals(
        polarity=polarity,
        intensity=intensity,
        relation=relation
    )