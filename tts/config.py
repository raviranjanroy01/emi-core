"""
TTS configuration loader.

Loads TTS settings from ``config/tts.yml`` (under the ``tts:`` key).
Falls back to built-in defaults when the file is missing or malformed.
"""

import logging
import os

import yaml

log = logging.getLogger(__name__)

DEFAULT_SAMPLE_RATE = 24000
DEFAULT_DEVICE = "cuda"
DEFAULT_MODEL_NAME = "Zyphra/Zonos-v0.1-transformer"
DEFAULT_REFERENCE_AUDIO = "tts/voices/emi_reference.wav"
DEFAULT_FALLBACK_TO_CPU = True

_CONFIG_PATH = os.path.join("config", "tts.yml")


def load_tts_config() -> dict:
    """Load TTS configuration, merging file values over defaults.

    Returns
    -------
    dict
        Flat dict with keys: model, device, reference_audio, sample_rate,
        fallback_to_cpu, enabled.
    """
    defaults = {
        "model": DEFAULT_MODEL_NAME,
        "device": DEFAULT_DEVICE,
        "reference_audio": DEFAULT_REFERENCE_AUDIO,
        "sample_rate": DEFAULT_SAMPLE_RATE,
        "fallback_to_cpu": DEFAULT_FALLBACK_TO_CPU,
        "enabled": True,
    }

    if not os.path.isfile(_CONFIG_PATH):
        log.info("TTS config not found at %s; using defaults", _CONFIG_PATH)
        return defaults

    try:
        with open(_CONFIG_PATH, "r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh)
    except Exception:
        log.warning("Failed to parse %s; using defaults", _CONFIG_PATH, exc_info=True)
        return defaults

    if not isinstance(raw, dict):
        log.warning("TTS config root is not a mapping; using defaults")
        return defaults

    tts = raw.get("tts", {})
    if not isinstance(tts, dict):
        tts = {}

    return {
        "model": tts.get("model", defaults["model"]),
        "device": tts.get("device", defaults["device"]),
        "reference_audio": tts.get("reference_audio", defaults["reference_audio"]),
        "sample_rate": tts.get("sample_rate", defaults["sample_rate"]),
        "fallback_to_cpu": tts.get("fallback_to_cpu", defaults["fallback_to_cpu"]),
        "enabled": tts.get("enabled", defaults["enabled"]),
    }
