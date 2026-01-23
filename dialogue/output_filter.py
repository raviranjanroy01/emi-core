import re


class OutputFilter:
    """
    Final enforcement layer before user sees text.
    This guarantees response_mode contracts.
    """

    def apply(self, raw_output, response_mode):
        # ---------- Absolute silence ----------
        if response_mode == "SILENT":
            return None

        if not raw_output:
            return None

        text = raw_output.strip()

        # ---------- Remove roleplay / narration ----------
        text = re.sub(r"\*.*?\*", "", text)
        text = re.sub(r"\(.*?\)", "", text)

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
                return None

        # ---------- Strip emojis ----------
        text = text.encode("ascii", errors="ignore").decode()

        # ---------- Mode-specific enforcement ----------

        # No questions outside NORMAL
        if response_mode in ("SHORT", "COLD", "REFUSAL"):
            text = re.sub(r"\?.*", "", text)

        # Strip apologies / empathy when forbidden
        if response_mode in ("COLD", "REFUSAL"):
            text = re.sub(
                r"\b(sorry|apologize|understand|i get it|i know how you feel)\b.*",
                "",
                text,
                flags=re.IGNORECASE,
            )

        # Hard length caps
        if response_mode == "REFUSAL":
            text = re.split(r"[.!?]", text)[0]
        elif response_mode == "COLD":
            text = re.split(r"[.!?]", text)[0]
        elif response_mode == "SHORT":
            parts = re.split(r"[.!?]", text)
            text = ".".join(parts[:1])

        # ---------- Final cleanup ----------
        text = text.strip(" .,-\n\t")

        if not text:
            return None

        return text