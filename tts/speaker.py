import logging

logger = logging.getLogger(__name__)


class EmiSpeaker:
    def __init__(self):
        self._enabled = False
        self._engine = None
        self._player = None

        try:
            from tts.config import load_tts_config
            config = load_tts_config()

            if not config.get("enabled", True):
                logger.info("TTS disabled by configuration")
                return

            from tts.engine import ZonosTTSEngine
            from tts.player import AudioPlayer

            self._engine = ZonosTTSEngine(config)
            self._player = AudioPlayer()

            if not self._engine.is_available():
                logger.warning("TTS engine not available — TTS disabled")
                return

            if not self._player.is_available():
                logger.warning("Audio player not available — TTS disabled")
                return

            self._enabled = True
            logger.info(f"TTS initialized with model: {config.get('model', 'unknown')}")

        except Exception as e:
            self._enabled = False
            logger.warning(f"TTS initialization failed: {e}")

    def speak(self, text: str, snapshot: dict) -> None:
        if not self._enabled or not text:
            return
        try:
            logger.debug(f"Synthesizing speech: {text[:60]}...")
            audio = self._engine.synthesize(text, snapshot)
            if audio is None:
                return
            self._player.play(audio, self._engine.sample_rate)
        except Exception as e:
            logger.error(f"TTS speak error: {e}")

    def toggle(self, enabled: bool) -> None:
        self._enabled = enabled
        logger.info(f"TTS {'enabled' if enabled else 'disabled'}")

    def is_enabled(self) -> bool:
        return self._enabled

    def shutdown(self) -> None:
        try:
            if self._player:
                self._player.stop()
            logger.info("TTS shut down")
        except Exception as e:
            logger.error(f"TTS shutdown error: {e}")
