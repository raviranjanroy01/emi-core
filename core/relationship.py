"""
Relationship Stage Tracker
Manages 4-stage relationship progression based on interaction patterns.

Stages:
    1. GUARDED_STRANGER  — Default. Cold, defensive, trust = 0
    2. RELUCTANT_FAMILIAR — Acknowledges user's existence, slight warmth leaks through
    3. HIDDEN_ATTACHMENT  — Cares but won't admit it. Indirect concern, denial of warmth
    4. QUIET_TRUST        — Occasional softness. Still tsundere, but genuinely open

Progression is SLOW and deterministic. Based on:
    - Total interaction count
    - Positive interaction ratio
    - Consecutive calm interactions
    - Absence of hostility streaks
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


# Stage constants
GUARDED_STRANGER = 1
RELUCTANT_FAMILIAR = 2
HIDDEN_ATTACHMENT = 3
QUIET_TRUST = 4

STAGE_NAMES = {
    GUARDED_STRANGER: "Guarded Stranger",
    RELUCTANT_FAMILIAR: "Reluctant Familiarity",
    HIDDEN_ATTACHMENT: "Hidden Attachment",
    QUIET_TRUST: "Quiet Trust",
}

# --- Progression thresholds ---
# Each stage requires ALL conditions to be met
STAGE_REQUIREMENTS = {
    # To reach Stage 2: need 15+ interactions, 60%+ positive ratio, no recent hostility
    RELUCTANT_FAMILIAR: {
        "min_interactions": 15,
        "min_positive_ratio": 0.55,
        "min_trust_score": 0.3,
        "max_recent_hostility": 2,   # max hostile in last 10 interactions
    },
    # To reach Stage 3: need 40+ interactions, 65%+ positive ratio, high trust
    HIDDEN_ATTACHMENT: {
        "min_interactions": 40,
        "min_positive_ratio": 0.60,
        "min_trust_score": 0.55,
        "max_recent_hostility": 1,
    },
    # To reach Stage 4: need 80+ interactions, 70%+ positive ratio, very high trust
    QUIET_TRUST: {
        "min_interactions": 80,
        "min_positive_ratio": 0.65,
        "min_trust_score": 0.75,
        "max_recent_hostility": 0,
    },
}

# --- Regression thresholds ---
# Sustained hostility can push stages BACK (but never below Stage 1)
REGRESSION_THRESHOLDS = {
    "hostile_streak_for_regression": 5,   # 5 consecutive hostile → drop 1 stage
    "trust_floor_for_regression": 0.15,   # trust below this → drop 1 stage
}


class RelationshipTracker:
    """
    Tracks the relationship stage between Emi and the user.
    
    Progression is intentionally slow (takes many interactions).
    Regression is faster (trust is hard to earn, easy to lose).
    
    This class is deterministic — no randomness, no LLM involvement.
    """

    def __init__(self):
        self.stage: int = GUARDED_STRANGER
        self.trust_score: float = 0.0        # [0.0, 1.0]
        self.total_interactions: int = 0
        self.positive_interactions: int = 0
        self.negative_interactions: int = 0
        self.neutral_interactions: int = 0
        
        # Recent interaction window (last 10)
        self.recent_relations: list = []
        self.max_recent: int = 10
        
        # Streak counters
        self.consecutive_hostile: int = 0
        self.consecutive_positive: int = 0

    # ---- Public API ----

    def update(self, relation: str, polarity: str) -> None:
        """
        Update relationship state after each interaction.
        
        Args:
            relation: Signal relation (caring, apologetic, neutral, dismissive, hostile)
            polarity: Signal polarity (positive, neutral, negative)
        """
        self.total_interactions += 1
        
        # Track relation in recent window
        self.recent_relations.append(relation)
        if len(self.recent_relations) > self.max_recent:
            self.recent_relations.pop(0)
        
        # Categorize interaction
        is_positive = relation in ("caring", "apologetic") or polarity == "positive"
        is_negative = relation == "hostile" or polarity == "negative"
        
        if is_positive:
            self.positive_interactions += 1
            self.consecutive_positive += 1
            self.consecutive_hostile = 0
        elif is_negative:
            self.negative_interactions += 1
            self.consecutive_hostile += 1
            self.consecutive_positive = 0
        else:
            self.neutral_interactions += 1
            # Neutral doesn't break positive streak but resets hostile
            self.consecutive_hostile = 0
        
        # Update trust score
        self._update_trust(relation, polarity)
        
        # Check for stage regression first (faster)
        self._check_regression()
        
        # Then check for stage progression (slower)
        self._check_progression()

    def get_stage(self) -> int:
        """Get current relationship stage (1-4)."""
        return self.stage

    def get_stage_name(self) -> str:
        """Get human-readable stage name."""
        return STAGE_NAMES.get(self.stage, "Unknown")

    def get_snapshot(self) -> Dict[str, Any]:
        """Get full relationship state for serialization."""
        return {
            "stage": self.stage,
            "stage_name": self.get_stage_name(),
            "trust_score": round(self.trust_score, 4),
            "total_interactions": self.total_interactions,
            "positive_interactions": self.positive_interactions,
            "negative_interactions": self.negative_interactions,
            "neutral_interactions": self.neutral_interactions,
            "positive_ratio": self._positive_ratio(),
            "recent_relations": list(self.recent_relations),
        }

    def load_from_snapshot(self, data: Dict[str, Any]) -> None:
        """Restore relationship state from saved data."""
        self.stage = data.get("stage", GUARDED_STRANGER)
        self.trust_score = data.get("trust_score", 0.0)
        self.total_interactions = data.get("total_interactions", 0)
        self.positive_interactions = data.get("positive_interactions", 0)
        self.negative_interactions = data.get("negative_interactions", 0)
        self.neutral_interactions = data.get("neutral_interactions", 0)
        self.recent_relations = data.get("recent_relations", [])
        
        # Clamp values
        self.stage = max(GUARDED_STRANGER, min(QUIET_TRUST, self.stage))
        self.trust_score = max(0.0, min(1.0, self.trust_score))

    # ---- Internal logic ----

    def _positive_ratio(self) -> float:
        """Calculate ratio of positive interactions."""
        if self.total_interactions == 0:
            return 0.0
        return self.positive_interactions / self.total_interactions

    def _recent_hostility_count(self) -> int:
        """Count hostile interactions in recent window."""
        return sum(1 for r in self.recent_relations if r == "hostile")

    def _update_trust(self, relation: str, polarity: str) -> None:
        """
        Update trust score based on interaction.
        
        Trust grows slowly on positive interactions.
        Trust drops faster on hostile interactions.
        This asymmetry is intentional — trust is earned slowly, lost quickly.
        """
        # Trust gains (small, cumulative)
        if relation == "caring":
            self.trust_score += 0.015
        elif relation == "apologetic":
            # Apologies matter more at higher stages
            bonus = 0.005 * self.stage
            self.trust_score += 0.01 + bonus
        elif polarity == "positive":
            self.trust_score += 0.008
        elif relation == "neutral" and polarity == "neutral":
            # Neutral interactions build tiny trust (consistency matters)
            self.trust_score += 0.003
        
        # Trust losses (faster than gains)
        if relation == "hostile":
            self.trust_score -= 0.04
        elif relation == "dismissive":
            self.trust_score -= 0.015
        elif polarity == "negative":
            self.trust_score -= 0.02
        
        # Consecutive positive streak bonus
        if self.consecutive_positive >= 5:
            self.trust_score += 0.005  # Small bonus for sustained kindness
        
        # Clamp
        self.trust_score = max(0.0, min(1.0, self.trust_score))

    def _check_progression(self) -> None:
        """Check if conditions are met to advance to next stage."""
        next_stage = self.stage + 1
        
        if next_stage > QUIET_TRUST:
            return  # Already at max stage
        
        requirements = STAGE_REQUIREMENTS.get(next_stage)
        if not requirements:
            return
        
        # ALL conditions must be met
        if self.total_interactions < requirements["min_interactions"]:
            return
        if self._positive_ratio() < requirements["min_positive_ratio"]:
            return
        if self.trust_score < requirements["min_trust_score"]:
            return
        if self._recent_hostility_count() > requirements["max_recent_hostility"]:
            return
        
        # Stage up
        old_stage = self.stage
        self.stage = next_stage
        logger.info(
            f"Relationship progressed: {STAGE_NAMES[old_stage]} → {STAGE_NAMES[self.stage]} "
            f"(trust={self.trust_score:.3f}, interactions={self.total_interactions})"
        )

    def _check_regression(self) -> None:
        """Check if sustained hostility should cause stage regression."""
        if self.stage <= GUARDED_STRANGER:
            return  # Can't go below Stage 1
        
        regress = False
        
        # Sustained hostile streak
        if self.consecutive_hostile >= REGRESSION_THRESHOLDS["hostile_streak_for_regression"]:
            regress = True
            logger.info(f"Regression triggered: {self.consecutive_hostile} consecutive hostile interactions")
        
        # Trust dropped too low for current stage
        if self.trust_score < REGRESSION_THRESHOLDS["trust_floor_for_regression"]:
            regress = True
            logger.info(f"Regression triggered: trust={self.trust_score:.3f} below floor")
        
        if regress:
            old_stage = self.stage
            self.stage = max(GUARDED_STRANGER, self.stage - 1)
            if old_stage != self.stage:
                logger.info(
                    f"Relationship regressed: {STAGE_NAMES[old_stage]} → {STAGE_NAMES[self.stage]}"
                )
