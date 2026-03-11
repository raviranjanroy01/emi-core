#!/usr/bin/env python3
# app/main.py

import os
import logging
from app.runtime import EmiRuntime
from diagnostics.recorder import DiagnosticRecorder
from diagnostics.visualizer import DiagnosticVisualizer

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

user_name = runtime.memory.get_user_name()
if user_name:
    print(f"User: {user_name}")
    session_count = runtime.memory.get_session_count()
    print(f"Session #{session_count}")
else:
    print("New user — first session")

print("Type messages (type 'exit' or 'quit' to finish)\n")

step = 0
while True:
    try:
        user = input(f"[{step}] You: ").strip()
        
        # Exit conditions
        if user.lower() in ("exit", "quit"):
            print("\nSaving session...")
            runtime.shutdown()
            print("Goodbye!\n")
            break
        
        # Skip empty input
        if not user:
            continue
        
        # Process and respond
        result = runtime.process_input(user)
        
        if result["reply"]:
            print(f"Emi: {result['reply']}")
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
