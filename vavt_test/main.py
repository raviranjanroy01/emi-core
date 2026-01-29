import threading
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

from state import EmiState
from emo_engine import VAVTEngine
from signals import Signals
from llm_signal_extractor import extract_signals
from visualiser import EmotionVisualizer

state = EmiState()
engine = VAVTEngine()
viz = EmotionVisualizer()
viz.reset_trail()


# ✅ DEFINE FIRST
def input_loop():
    print("Type messages (exit to stop)\n")
    while True:
        user_input = input("> ")
        if user_input.lower() == "exit":
            break

        sig_data = extract_signals(user_input)

        # correction rule
        if sig_data["relation"] == "apologetic":
            sig_data["polarity"] = "positive"

        signals = Signals(
            sig_data["polarity"],
            sig_data["intensity"],
            sig_data["relation"]
        )

        engine.update(state, signals)
        viz.update_state(state)

        print("Signals:", sig_data)
        print("State:", vars(state))
        print("-" * 40)


# ✅ THEN START THREAD
threading.Thread(target=input_loop, daemon=True).start()

# ✅ GUI MUST BE LAST AND ON MAIN THREAD
viz.start()