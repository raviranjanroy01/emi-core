from abc import ABC, abstractmethod

class DiagnosticObserver(ABC):
    @abstractmethod
    def on_step(self, snapshot: dict):
        """
        Called once per user interaction step.
        Snapshot is read-only diagnostic data.
        """
        pass
