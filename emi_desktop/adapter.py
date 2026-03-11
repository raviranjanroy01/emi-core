import os
import logging
from app.runtime import EmiRuntime

logger = logging.getLogger(__name__)


class EmiAdapter:
    """
    Desktop GUI adapter for emi-core.

    This class is the ONLY bridge between GUI and core.
    """

    def __init__(self, model_name: str = None):
        """
        Initialize the adapter with a specific model.
        
        Args:
            model_name: Ollama model name (defaults to EMI_MODEL env var or 'emi-llama')
        """
        if model_name is None:
            model_name = os.getenv("EMI_MODEL", "emi-llama")
        
        logger.info(f"Initializing EmiAdapter with model: {model_name}")
        
        try:
            self.runtime = EmiRuntime(model_name=model_name)
            self.model_name = model_name
        except Exception as e:
            logger.error(f"Failed to initialize EmiRuntime: {e}")
            raise
        
        self.last_snapshot = None

    def send(self, user_text: str) -> str:
        """
        Send user input to Emi and return reply (or empty string).
        
        Args:
            user_text: User's input message
            
        Returns:
            Emi's response text (may be empty if silent mode)
        """
        if not isinstance(user_text, str) or not user_text.strip():
            logger.warning("Received invalid user input")
            return ""
        
        try:
            result = self.runtime.process_input(user_text)
            
            # Save snapshot for optional diagnostics
            self.last_snapshot = result.get("snapshot")
            
            reply = result.get("reply") or ""
            return str(reply)
            
        except Exception as e:
            logger.error(f"Error processing input: {e}")
            return ""

    def get_last_snapshot(self):
        """
        Read-only access for diagnostics viewers.
        
        Returns:
            Last emotional state snapshot
        """
        return self.last_snapshot

    def get_state_info(self):
        """Get current state including relationship info."""
        return self.runtime.get_state_snapshot()

    def shutdown(self):
        """Save memory and shut down gracefully."""
        try:
            self.runtime.shutdown()
            logger.info("EmiAdapter shutdown complete")
        except Exception as e:
            logger.error(f"Shutdown error: {e}")

    def reset_session(self):
        """
        Reset the emotional session cleanly.
        """
        try:
            logger.info("Resetting emotional session")
            self.runtime = EmiRuntime(model_name=self.model_name)
            self.last_snapshot = None
        except Exception as e:
            logger.error(f"Failed to reset session: {e}")
