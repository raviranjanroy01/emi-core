#!/usr/bin/env python3
# app/main.py

import os
import logging
from app.runtime import EmiRuntime
from diagnostics.recorder import DiagnosticRecorder
from diagnostics.visualizer import DiagnosticVisualizer

# TTS — optional, graceful fallback if not installed
try:
    from tts import EmiSpeaker
    speaker = EmiSpeaker()
    if speaker.is_enabled():
        _tts_status = "Voice output enabled"
    else:
        _tts_status = "Voice output disabled (TTS not available)"
except Exception as e:
    speaker = None
    _tts_status = f"Voice output disabled ({e})"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Get model from environment or use default
model_name = os.getenv("EMI_MODEL", "emi-llama")
logger.info(f"Initializing with model: {model_name}")

try:
    runtime = EmiRuntime(model_name=model_name)
except Exception as e:
    logger.error(f"Failed to initialize runtime: {e}")
    logger.error("Make sure Ollama is running and the model is installed:")
    logger.error("  ollama pull emi-llama")
    exit(1)

recorder = DiagnosticRecorder()
runtime.attach_observer(recorder)

# Show session info
state_info = runtime.get_state_snapshot()
rel_name = state_info.get("relationship_name", "Unknown")
trust = state_info.get("trust_score", 0.0)

print("\n=== EMI Core - Interactive CLI ===")
print(f"Model: {model_name}")
print(f"Relationship: {rel_name} (trust: {trust:.2f})")
print(f"TTS: {_tts_status}")

user_name = runtime.memory.get_user_name()
if user_name:
    print(f"User: {user_name}")
    session_count = runtime.memory.get_session_count()
    print(f"Session #{session_count}")
else:
    print("New user — first session")

print("Type messages (type 'exit' or 'quit' to finish)")
print("Voice commands: 'voice on' / 'voice off'\n")

step = 0
while True:
    try:
        user = input(f"[{step}] You: ").strip()
        
        # Exit conditions
        if user.lower() in ("exit", "quit"):
            print("\nSaving session...")
            runtime.shutdown()
            if speaker:
                speaker.shutdown()
            print("Goodbye!\n")
            break
        
        # Voice toggle commands
        if user.lower() == "voice on":
            if speaker:
                speaker.toggle(True)
                print("    [Voice output enabled]\n")
            else:
                print("    [TTS not available]\n")
            continue
        if user.lower() == "voice off":
            if speaker:
                speaker.toggle(False)
                print("    [Voice output disabled]\n")
            continue
        
        # Skip empty input
        if not user:
            continue
        
        # Process and respond
        result = runtime.process_input(user)
        
        if result["reply"]:
            print(f"Emi: {result['reply']}")
            # TTS — speak the reply with emotion conditioning
            if speaker and speaker.is_enabled():
                speaker.speak(result["reply"], result.get("snapshot", {}))
        else:
            print("Emi: [silent]")
        
        # Show emotional + relationship state
        snapshot = result.get("snapshot", {})
        state = snapshot.get("state", {})
        rel = snapshot.get("relationship", {})
        hidden = snapshot.get("hidden_emotion", {})
        defense = snapshot.get("defense", {})
        
        if state:
            anger = state.get('anger_level', 0)
            mode = snapshot.get('response_mode', '?')
            stage_name = rel.get('stage_name', '?')
            trust_val = rel.get('trust', 0.0)
            hidden_emo = hidden.get('current_hidden', 'neutral')
            active_def = defense.get('active_defense', 'none')
            
            info_parts = [
                f"Anger:{anger}",
                f"Mode:{mode}",
                f"Stage:{stage_name}",
                f"Trust:{trust_val:.2f}",
            ]
            # Only show hidden/defense if interesting
            if hidden_emo != "neutral":
                info_parts.append(f"Hidden:{hidden_emo}")
            if active_def != "none":
                info_parts.append(f"Defense:{active_def}")
            
            print(f"    [{' | '.join(info_parts)}]\n")
        
        step += 1
        
    except KeyboardInterrupt:
        print("\n\nSaving session...")
        runtime.shutdown()
        if speaker:
            speaker.shutdown()
        print("Interrupted. Session saved.\n")
        break
    except Exception as e:
        logger.error(f"Error processing input: {e}")
        print(f"Error: {e}\n")

# After session ends
if recorder.history:
    logger.info(f"Recorded {len(recorder.history)} interactions")
    try:
        viz = DiagnosticVisualizer(recorder.get_history())
        viz.show()
    except Exception as e:
        logger.warning(f"Could not display visualization: {e}")
else:
    logger.info("No interactions recorded")
