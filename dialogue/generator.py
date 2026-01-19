import subprocess

class DialogueGenerator:
    """
    Generates dialogue text using an LLM.
    Emotion and behavior are controlled via prompt constraints.
    """

    def __init__(self, model_name: str):
        self.model = model_name

    def generate(self, system_prompt: str, user_text: str) -> str:
        prompt = f"""
{system_prompt}

User says:
\"{user_text}\"
"""

        result = subprocess.run(
            ["ollama", "run", self.model],
            input=prompt,
            text=True,
            encoding="utf-8",
            errors="ignore",
            capture_output=True
        )

        return result.stdout.strip()