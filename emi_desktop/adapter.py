from app.runtime import EmiRuntime


class EmiAdapter:
    """
    Desktop GUI adapter for emi-core.

    This class is the ONLY bridge between GUI and core.
    """

    def __init__(self, model_name="emi-llama"):
        self.runtime = EmiRuntime(model_name=model_name)
        self.last_snapshot = None

    def send(self, user_text: str):
        """
        Send user input to Emi and return reply (or None).
        """
        result = self.runtime.process_input(user_text)

        # Save snapshot for optional diagnostics
        self.last_snapshot = result.get("snapshot")

        return result.get("reply")

    def get_last_snapshot(self):
        """
        Read-only access for diagnostics viewers.
        """
        return self.last_snapshot

    def reset_session(self):
        """
        Reset the emotional session cleanly.
        """
        self.runtime = EmiRuntime(model_name=self.runtime.extractor.model)
        self.last_snapshot = None