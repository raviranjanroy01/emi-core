"""Main orchestration for EMI emotional system.

Integrates:
- Perception (signal extraction + rules)
- Emotional engine (deterministic state evolution)
- Relationship tracking (4-stage progression)
- Hidden emotion layer (3-layer emotional model)
- Defense mechanisms (deflection, denial, irritation, withdrawal)
- Memory (short-term session + long-term persistent)
- Response policy (mode selection)
- Prompt builder (constraint construction with full personality)
- Dialogue generator (LLM text synthesis)
- Output filter (hard enforcement)
"""

import logging
import os
from typing import Dict, Any, Optional, List

from core.state import EmotionalState
from core.engine import EmotionalEngine
from core.relationship import RelationshipTracker
from core.hidden_emotion import HiddenEmotionTracker
from core.defense import DefenseMechanism
from dialogue.prompt_builder import PromptBuilder
from dialogue.response_policy import ResponsePolicy
from dialogue.generator import DialogueGenerator
from dialogue.output_filter import OutputFilter
from perception.extractor import SignalExtractor
from perception.rules import apply_signal_rules
from memory.arbitrator import MemoryArbitrator

logger = logging.getLogger(__name__)


class EmiRuntime:
    """
    Orchestrates the full perception -> emotion -> response pipeline.
    
    Enhanced pipeline:
    1. Extract signals (LLM perception)
    2. Apply signal rules (deterministic correction)
    3. Update emotional state (deterministic engine, stage-aware)
    4. Update relationship tracker
    5. Update hidden emotion layer
    6. Select defense mechanism
    7. Decide response mode (stage-aware policy)
    8. Build constraint prompt (personality + defense + leak + memory)
    9. Generate dialogue (LLM synthesis)
    10. Apply output filter (hard enforcement)
    11. Record to memory
    12. Notify observers
    """

    def __init__(self, model_name: str):
        """Initialize the runtime with specified model.
        
        Args:
            model_name: Ollama model name to use
            
        Raises:
            ValueError: If model_name is empty or invalid
        """
        if not model_name or not isinstance(model_name, str):
            raise ValueError("model_name must be a non-empty string")
        
        # Core emotion system
        self.state = EmotionalState()
        self.engine = EmotionalEngine()

        # Personality subsystems
        self.relationship = RelationshipTracker()
        self.hidden_emotion = HiddenEmotionTracker()
        self.defense = DefenseMechanism()

        # Perception system — uses raw base model (no personality prompt)
        # so classification is clean: no character bleeding, no refusals
        base_model = os.getenv("EMI_BASE_MODEL", "llama3:8b-instruct-q5_K_M")
        self.extractor = SignalExtractor(base_model)

        # Response policy and dialogue
        self.response_policy = ResponsePolicy()
        self.prompt_builder = PromptBuilder()
        self.dialogue_generator = DialogueGenerator(model_name)
        self.output_filter = OutputFilter()

        # Memory system
        self.memory = MemoryArbitrator()

        # Observer pattern for diagnostics
        self.observers: List[Any] = []
        self.step = 0

        # Short-term interaction context
        self.last_user_relation: Optional[str] = None

        # Initialize memory (load long-term, restore relationship)
        self._init_memory()

    def _init_memory(self) -> None:
        """Load memory and restore relationship state from previous sessions."""
        try:
            session_info = self.memory.start_session()
            
            # Restore relationship state from long-term memory
            relationship_data = session_info.get("relationship_data", {})
            if relationship_data:
                self.relationship.load_from_snapshot(relationship_data)
                logger.info(
                    f"Restored relationship: {self.relationship.get_stage_name()} "
                    f"(trust={self.relationship.trust_score:.3f})"
                )
        except Exception as e:
            logger.error(f"Memory initialization failed (continuing without): {e}")

    def attach_observer(self, observer: Any) -> None:
        """Attach an observer for diagnostic purposes.
        
        Args:
            observer: Observer with on_step() method
        """
        if observer and hasattr(observer, 'on_step'):
            self.observers.append(observer)

    def process_input(self, user_text: str) -> Dict[str, Any]:
        """
        Process one user interaction step through the full pipeline.
        
        Args:
            user_text: User's input message
            
        Returns:
            Dictionary with 'reply', 'snapshot', and personality context
        """
        # Validate input
        if not isinstance(user_text, str):
            logger.warning(f"Invalid input type: {type(user_text)}")
            return {"reply": "", "snapshot": {}}
        
        if not user_text.strip():
            logger.debug("Empty input received")
            return {"reply": "", "snapshot": {}}

        try:
            # ===== PERCEPTION PHASE =====
            
            # 1. Signal extraction (LLM as classifier)
            raw_signals = self.extractor.extract(user_text)

            # 2. Deterministic corrections
            signals = apply_signal_rules(raw_signals)

            # ===== EMOTIONAL EVOLUTION PHASE =====

            # 3. Get current relationship stage
            rel_stage = self.relationship.get_stage()

            # 4. Emotional state evolution (stage-aware)
            success = self.engine.update(self.state, signals, rel_stage)
            if not success:
                logger.warning("Emotional update failed, continuing with current state")

            # 5. Update relationship tracker
            self.relationship.update(signals.relation, signals.polarity)

            # ===== RESPONSE DECISION PHASE =====

            # 6. Decide response mode (stage-aware)
            response_mode = self.response_policy.decide(
                self.state, signals, self.last_user_relation, rel_stage
            )

            # 7. Update hidden emotion layer
            self.hidden_emotion.update(
                self.state,
                signals.relation,
                signals.polarity,
                rel_stage,
                response_mode,
            )

            # 8. Select defense mechanism
            active_defense = self.defense.select(
                self.state,
                signals.relation,
                signals.polarity,
                self.hidden_emotion.current_hidden,
                rel_stage,
                response_mode,
            )

            # ===== PROMPT CONSTRUCTION PHASE =====

            # 9. Get defense constraint text
            defense_constraint = self.defense.get_prompt_constraint(
                active_defense, self.hidden_emotion.current_hidden
            )

            # 10. Get hidden emotion leak hint
            leak_hint = self.hidden_emotion.get_leak_hint()

            # 11. Get memory context
            memory_context = self.memory.get_conversation_context(recent_count=4)

            # 12. Build full constraint-focused prompt
            system_prompt = self.prompt_builder.build(
                state=self.state,
                response_mode=response_mode,
                relationship_stage=rel_stage,
                defense_constraint=defense_constraint,
                leak_hint=leak_hint,
                memory_context=memory_context,
            )

            # ===== GENERATION PHASE =====

            # 13. Generate raw dialogue
            raw_reply = self.dialogue_generator.generate(system_prompt, user_text)

            # 14. Apply output filter (enforce response_mode contract)
            final_reply = self.output_filter.apply(raw_reply, response_mode)
            if final_reply is None:
                final_reply = ""

            # ===== POST-PROCESSING PHASE =====

            # 15. Create comprehensive state snapshot
            snapshot = {
                "step": self.step,
                "signals": {
                    "polarity": signals.polarity,
                    "intensity": signals.intensity,
                    "relation": signals.relation,
                },
                "state": {
                    "valence": round(self.state.valence, 4),
                    "arousal": round(self.state.arousal, 4),
                    "tension": round(self.state.tension, 4),
                    "vulnerability": round(self.state.vulnerability, 4),
                    "anger_level": self.state.anger_level,
                },
                "response_mode": response_mode,
                "relationship": {
                    "stage": rel_stage,
                    "stage_name": self.relationship.get_stage_name(),
                    "trust": round(self.relationship.trust_score, 4),
                },
                "hidden_emotion": self.hidden_emotion.get_snapshot(),
                "defense": self.defense.get_snapshot(),
            }

            # 16. Record exchange in memory
            self.memory.record_exchange(
                user_text=user_text,
                emi_reply=final_reply,
                emotion_snapshot=snapshot.get("state", {}),
                response_mode=response_mode,
                signals=snapshot.get("signals", {}),
            )

            # 17. Notify observers
            for observer in self.observers:
                try:
                    observer.on_step(snapshot)
                except Exception as e:
                    logger.error(f"Observer error: {e}")

            # 18. Update short-term interaction context
            if signals.relation == "apologetic":
                self.last_user_relation = "apologetic"
            else:
                self.last_user_relation = signals.relation

            self.step += 1
            
            return {
                "reply": final_reply,
                "snapshot": snapshot,
            }
            
        except Exception as e:
            logger.error(f"Error in process_input: {e}", exc_info=True)
            return {
                "reply": "",
                "snapshot": {"error": str(e)},
            }

    def get_state_snapshot(self) -> Dict[str, Any]:
        """
        Get read-only view of current full state.
        
        Returns:
            Dictionary with emotional, relationship, and personality state
        """
        return {
            "valence": self.state.valence,
            "arousal": self.state.arousal,
            "tension": self.state.tension,
            "vulnerability": self.state.vulnerability,
            "anger_level": self.state.anger_level,
            "relationship_stage": self.relationship.get_stage(),
            "relationship_name": self.relationship.get_stage_name(),
            "trust_score": self.relationship.trust_score,
            "hidden_emotion": self.hidden_emotion.current_hidden,
        }

    def shutdown(self) -> None:
        """
        Graceful shutdown — save all persistent state.
        Call this when the session ends.
        """
        try:
            final_state = {
                "valence": self.state.valence,
                "arousal": self.state.arousal,
                "tension": self.state.tension,
                "vulnerability": self.state.vulnerability,
                "anger_level": self.state.anger_level,
            }
            relationship_snapshot = self.relationship.get_snapshot()
            
            self.memory.end_session(final_state, relationship_snapshot)
            logger.info("Runtime shutdown complete — memory saved")
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
