# Voice Reference Files

Place your reference voice audio file(s) here for Emi's TTS voice identity.

## Requirements

- **Format**: WAV (16-bit PCM recommended)
- **Sample Rate**: 16kHz or higher (24kHz+ preferred)
- **Channels**: Mono
- **Duration**: 5–10 seconds of clean speech recommended
- **Content**: Natural conversational speech (not narration)

## Tips

- Use a clean segment without background noise
- Avoid segments with music, sound effects, or other speakers
- The reference defines Emi's voice identity — choose a segment that matches the desired character voice
- You can test multiple clips to find the best match
- Trim with Audacity or any audio editor: File → Export → WAV (16-bit PCM)

## File Naming

The default expected filename is `emi_reference.wav`.
You can change this in `config/tts.yml` under `reference_audio`.

## From a Longer Recording

If you have a longer recording (e.g., 2+ minutes):
1. Open in Audacity
2. Select the best 5–10 second segment (clear speech, natural tone)
3. Export selection as WAV
4. Save as `emi_reference.wav` in this directory
