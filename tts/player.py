import logging

logger = logging.getLogger(__name__)

try:
    import sounddevice as sd
    _available = True
except ImportError:
    sd = None
    _available = False
    logger.debug("sounddevice not installed — audio playback unavailable")


class AudioPlayer:
    def __init__(self):
        self._available = _available
        self._sd = sd

    def play(self, audio, sample_rate: int) -> bool:
        if not self._available:
            logger.warning("Cannot play audio: sounddevice not available")
            return False
        try:
            if audio is None or len(audio) == 0:
                logger.warning("Cannot play audio: empty or None audio data")
                return False
            self._sd.play(audio, sample_rate)
            return True
        except Exception as e:
            logger.error(f"Audio playback error: {e}")
            return False

    def stop(self):
        if not self._available:
            return
        try:
            self._sd.stop()
        except Exception as e:
            logger.error(f"Error stopping audio: {e}")

    def is_playing(self) -> bool:
        if not self._available:
            return False
        try:
            stream = self._sd.get_stream()
            return stream.active if stream else False
        except Exception:
            return False

    def is_available(self) -> bool:
        return self._available
