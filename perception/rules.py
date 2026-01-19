from perception.signal_types import Signals


def apply_signal_rules(raw: dict) -> Signals:
    """
    Apply hard correction rules to raw LLM output.
    """

    polarity = raw.get("polarity", "neutral")
    intensity = raw.get("intensity", "low")
    relation = raw.get("relation", "neutral")

    # --- Rule 1: Apology overrides polarity ---
    if relation == "apologetic":
        polarity = "positive"

    # --- Rule 2: Hostility implies negative ---
    if relation == "hostile":
        polarity = "negative"

    # --- Rule 3: High intensity hostility ---
    if relation == "hostile" and intensity != "high":
        intensity = "high"

    # --- Rule 4: Caring cannot be negative ---
    if relation == "caring" and polarity == "negative":
        polarity = "neutral"

    return Signals(
        polarity=polarity,
        intensity=intensity,
        relation=relation
    )