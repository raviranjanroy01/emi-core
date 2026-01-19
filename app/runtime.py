from core.state import EmotionalState
from core.engine import EmotionalEngine
from dialogue.response_policy import ResponsePolicy

from perception.extractor import SignalExtractor
from perception.rules import apply_signal_rules


class EmiRuntime:
    """
    Orchestrates perception -> emotion.
    No dialogue generation here (yet).
    """

    def __init__(self, model_name: str):
        # Core emotion system
        self.state = EmotionalState()
        self.engine = EmotionalEngine()

        # Perception system
        self.extractor = SignalExtractor(model_name)

        # ---- for response mode ----
        self.response_policy = ResponsePolicy()

        # ---- visualizer ----
        self.observers = []
        self.step = 0

    def attach_observer(self, observer):
        self.observers.append(observer)

    def process_input(self, user_text: str):
        """
        Process one user interaction step.
        """

        # 1. Perception (LLM)
        raw_signals = self.extractor.extract(user_text)

        # 2. Deterministic corrections
        signals = apply_signal_rules(raw_signals)

        # 3. Emotional evolution
        self.engine.update(self.state, signals)

        # 4. Return state snapshot (for visualization / dialogue)
        self.engine.update(self.state, signals)

        # 5. Decides response mode
        response_mode = self.response_policy.decide(self.state)

        snapshot = {
            "step": self.step,
            "signals": {
                "polarity": signals.polarity,
                "intensity": signals.intensity,
                "relation": signals.relation
            },
            "state": {
                "valence": self.state.valence,
                "arousal": self.state.arousal,
                "tension": self.state.tension,
                "vulnerability": self.state.vulnerability,
                "anger_level": self.state.anger_level
            },
            "response_mode": response_mode
        }

        for obs in self.observers:
            obs.on_step(snapshot)

        self.step += 1
        return snapshot


    def _state_snapshot(self):
        """
        Read-only view of emotional state.
        """
        return {
            "valence": self.state.valence,
            "arousal": self.state.arousal,
            "tension": self.state.tension,
            "vulnerability": self.state.vulnerability,
            "anger_level": self.state.anger_level
        }
