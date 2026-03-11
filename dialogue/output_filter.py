"""Output filtering to enforce response mode contracts.

The output filter is the final enforcement layer that guarantees
that responses match the constraints set by the response_policy and
dialeogue_generator, independent of what the LLM generates.
"""

import re
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class OutputFilter:
    """
    Final enforcement layer before user sees text.
    This guarantees response_mode contracts.
    """

    def apply(self, raw_output: Optional[str], response_mode: str) -> Optional[str]:
        """
        Apply output filtering based on response mode.
        
        Args:
            raw_output: Generated response text (may be None or empty)
            response_mode: NORMAL, SHORT, COLD, REFUSAL, or SILENT
            
        Returns:
            Filtered response text or None
        """
        # ---------- Absolute silence ----------
        if response_mode == "SILENT":
            return None

        if not raw_output or not isinstance(raw_output, str):
            return None

        text = raw_output.strip()
        if not text:
            return None

        # ---------- Remove roleplay / narration ----------
        text = re.sub(r"\*.*?\*", "", text)  # *actions*
        text = re.sub(r"\(.*?\)", "", text)   # (descriptions)

        # ---------- Strip assistant/meta language ----------
        banned_phrases = [
            "as an ai",
            "as a language model",
            "i am programmed",
            "i cannot",
            "i'm just",
            "i am just",
        ]

        lowered = text.lower()
        for phrase in banned_phrases:
            if phrase in lowered:
                logger.debug(f"Filtered output due to banned phrase: {phrase}")
                return None

        # ---------- Strip emojis ----------
        text = text.encode("ascii", errors="ignore").decode()

        # ---------- Mode-specific enforcement ----------

        # No questions outside NORMAL
        if response_mode in ("SHORT", "COLD", "REFUSAL"):
            # Only remove content AFTER question mark, not the question mark itself
            # Original bug: r"\?.*" removes everything after ?, including important text
            # Fixed: Only remove if question is at end of sentence
            text = re.sub(r"\?\s*$", "", text)  # Remove trailing question only
            if not text.strip():
                # If only a question, return None
                text = None

        # Strip apologies / empathy when forbidden
        if response_mode in ("COLD", "REFUSAL"):
            text = re.sub(
                r"\b(sorry|apologize|understand|i get it|i know how you feel|my apologies|excuse me)\b.*",
                "",
                text,
                flags=re.IGNORECASE,
            )

        if text:
            text = text.strip()

        # Hard length caps
        if response_mode == "REFUSAL":
            # One sentence max
            sentences = re.split(r"[.!?]", text or "")
            text = sentences[0] if sentences else None
        elif response_mode == "COLD":
            # One sentence max
            sentences = re.split(r"[.!?]", text or "")
            text = sentences[0] if sentences else None
        elif response_mode == "SHORT":
            # One sentence max
            sentences = re.split(r"[.!?]", text or "")
            text = sentences[0] if sentences else None

        # ---------- Final cleanup ----------
        if text:
            text = text.strip(" .,-\n\t")

        if not text:
            return None

        return text