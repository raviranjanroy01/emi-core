from dataclasses import dataclass

@dataclass
class Signals:
    polarity: str      # "positive" | "neutral" | "negative"
    intensity: str     # "low" | "medium" | "high"
    relation: str      # "caring" | "hostile" | "apologetic" | "dismissive" | "neutral"