# app/main.py

from app.runtime import EmiRuntime
from diagnostics.recorder import DiagnosticRecorder
from diagnostics.visualizer import DiagnosticVisualizer

runtime = EmiRuntime(model_name="emi-llama")

recorder = DiagnosticRecorder()
runtime.attach_observer(recorder)

print("Type messages (exit to finish)\n")

while True:
    user = input("> ")
    if user == "exit":
        break
    runtime.process_input(user)

# After session ends
viz = DiagnosticVisualizer(recorder.get_history())
viz.show()
