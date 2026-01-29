from core.state import EmotionalState
from core.engine import EmotionalEngine
from dialogue.prompt_builder import PromptBuilder
from dialogue.response_policy import ResponsePolicy
from dialogue.generator import DialogueGenerator
from dialogue.output_filter import OutputFilter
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

        # ---- dialogue components ----
        self.prompt_builder = PromptBuilder()
        #self.response_policy = ResponsePolicy()
        self.dialogue_generator = DialogueGenerator(model_name)
        self.output_filter = OutputFilter()

        # ---- visualizer ----
        self.observers = []
        self.step = 0

        self.last_user_relation = None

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
        #self.engine.update(self.state, signals)

        # 5. Decides response mode
        response_mode = self.response_policy.decide(self.state, signals, self.last_user_relation)

        # Build prompt constraints
        system_prompt = self.prompt_builder.build(self.state, response_mode)

        # Generate raw dialogue (may be empty)
        raw_reply = self.dialogue_generator.generate(system_prompt, user_text)

        # Apply output filter
        final_reply = self.output_filter.apply(raw_reply, response_mode)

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

        # Update short-term interaction context
        if signals.relation == "apologetic":
            self.last_user_relation = "apologetic"
        else:
            self.last_user_relation = signals.relation

        self.step += 1
        return {
            "reply": final_reply,
            "snapshot": snapshot
        }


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
