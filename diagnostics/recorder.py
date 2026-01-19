from diagnostics.observer import DiagnosticObserver

class DiagnosticRecorder(DiagnosticObserver):
    def __init__(self):
        self.history = []

    def on_step(self, snapshot: dict):
        # store immutable copy
        self.history.append(snapshot.copy())

    def get_history(self):
        return self.history
