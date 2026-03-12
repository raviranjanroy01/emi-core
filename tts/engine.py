"""Zonos TTS engine wrapper — loads once, synthesizes with emotion conditioning."""

import logging
import os
import platform

logger = logging.getLogger(__name__)

# espeak-ng detection for Windows
if platform.system() == "Windows":
    _espeak_dll = os.path.join(os.environ.get("ProgramFiles", ""), "eSpeak NG", "libespeak-ng.dll")
    if os.path.isfile(_espeak_dll):
        os.environ.setdefault("PHONEMIZER_ESPEAK_LIBRARY", _espeak_dll)
    # Disable torch.compile on Windows when MSVC is not available
    os.environ.setdefault("TORCHDYNAMO_DISABLE", "1")

try:
    import torch
    import torchaudio
    from zonos.model import Zonos
    from zonos.conditioning import make_cond_dict
    ZONOS_AVAILABLE = True
except ImportError:
    ZONOS_AVAILABLE = False


class ZonosTTSEngine:
    """Wraps the Zonos TTS model for emotion-conditioned speech synthesis."""

    def __init__(self, config: dict):
        self._available = False
        self._sample_rate = config.get("sample_rate", 24000)

        if not ZONOS_AVAILABLE:
            logger.warning("Zonos/torch not installed — TTS engine unavailable")
            return

        device = config.get("device", "cpu")
        fallback_to_cpu = config.get("fallback_to_cpu", True)

        try:
            try:
                self._model = Zonos.from_pretrained(config["model"], device=device)
                self._device = device
            except RuntimeError:
                if fallback_to_cpu and device != "cpu":
                    logger.warning("CUDA load failed, falling back to CPU")
                    self._model = Zonos.from_pretrained(config["model"], device="cpu")
                    self._device = "cpu"
                else:
                    raise

            wav, sr = torchaudio.load(config["reference_audio"])
            self._speaker_embedding = self._model.make_speaker_embedding(wav, sr)
            self._speaker_embedding = self._speaker_embedding.to(self._device)

            self._available = True
            logger.info("Zonos TTS engine loaded on %s", self._device)
        except Exception:
            logger.exception("Failed to initialize Zonos TTS engine")

    def synthesize(self, text: str, emotion_snapshot: dict):
        if not self._available or not text or not text.strip():
            return None

        try:
            from tts.emotion_mapper import map_emi_to_zonos

            params = map_emi_to_zonos(emotion_snapshot)

            cond_dict = make_cond_dict(
                text=text,
                speaker=self._speaker_embedding,
                emotion=params["emotion"],
                speaking_rate=params["speaking_rate"],
                pitch_std=params["pitch_std"],
                language="en-us",
                device=self._device,
            )
            conditioning = self._model.prepare_conditioning(cond_dict)
            # ~86 tokens per second of audio at 44kHz/512 hop.
            # Estimate ~0.15s per word, add 1s margin.
            word_count = len(text.split())
            est_seconds = max(2.0, word_count * 0.15 + 1.0)
            max_tokens = min(int(est_seconds * 86), 2580)
            codes = self._model.generate(conditioning, max_new_tokens=max_tokens)
            audio = self._model.autoencoder.decode(codes)
            self._sample_rate = self._model.autoencoder.sampling_rate
            return audio.squeeze().cpu().numpy()
        except Exception:
            logger.exception("TTS synthesis failed")
            return None

    def is_available(self) -> bool:
        return self._available

    @property
    def sample_rate(self) -> int:
        return self._sample_rate
