import subprocess
import logging
from typing import Optional

logger = logging.getLogger(__name__)

class DialogueGenerator:
    """
    Generates dialogue text using an LLM.
    Emotion and behavior are controlled via prompt constraints.
    """

    def __init__(self, model_name: str, timeout: int = 30):
        if not model_name or not isinstance(model_name, str):
            raise ValueError("model_name must be a non-empty string")
        self.model = model_name
        self.timeout = timeout

    def generate(self, system_prompt: str, user_text: str) -> Optional[str]:
        """Generate dialogue using LLM with error handling.
        
        Args:
            system_prompt: Constraint prompt for emotional control
            user_text: User's input text
            
        Returns:
            Generated dialogue text, or empty string on failure
        """
        if not isinstance(system_prompt, str) or not isinstance(user_text, str):
            logger.warning(f"Invalid prompt types: {type(system_prompt)}, {type(user_text)}")
            return ""
            
        prompt = f"""
{system_prompt}

User says:
\"{user_text}\"
"""

        try:
            result = subprocess.run(
                ["ollama", "run", self.model],
                input=prompt,
                text=True,
                encoding="utf-8",
                errors="replace",
                capture_output=True,
                timeout=self.timeout
            )
            
            # Check for execution errors
            if result.returncode != 0:
                logger.error(f"Ollama failed with return code {result.returncode}: {result.stderr}")
                return ""
            
            # Check for output
            output = result.stdout.strip()
            if not output:
                logger.warning("Ollama returned empty output")
                return ""
                
            return output
            
        except FileNotFoundError:
            logger.error("Ollama not found in PATH. Install from https://ollama.ai/")
            return ""
        except subprocess.TimeoutExpired:
            logger.error(f"Ollama timed out after {self.timeout}s")
            return ""
        except Exception as e:
            logger.error(f"Unexpected error during dialogue generation: {type(e).__name__}: {e}")
            return ""