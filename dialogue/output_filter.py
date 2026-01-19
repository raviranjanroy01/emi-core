import re


class OutputFilter:
    """
    Final enforcement layer before user sees text.
    """

    def apply(self, raw_output, response_mode):
        # --- Absolute silence ---
        if response_mode == "SILENT":
            return None

        if not raw_output:
            return None

        text = raw_output.strip()

        # --- Remove narration / roleplay markers ---
        text = re.sub(r"\*.*?\*", "", text)
        text = re.sub(r"\(.*?\)", "", text)

        # --- Remove assistant/meta language ---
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
                return None

        # --- Enforce brevity ---
        if response_mode in ("SHORT", "COLD", "REFUSAL"):
            sentences = re.split(r"(?<=[.!?])\s+", text)
            text = " ".join(sentences[:2])

        # --- Strip emojis ---
        text = text.encode("ascii", errors="ignore").decode()

        # --- Final cleanup ---
        text = text.strip()

        if not text:
            return None

        return text