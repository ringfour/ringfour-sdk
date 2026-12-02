"""Synchronous facade for the same persistent agent guard contract."""
class Guard:
    def __init__(self, runner, guard):self._runner,self._guard=runner,guard
    @property
    def id(self):
        """Return the Agent-assigned guard ID, if the guard is open."""
        return self._guard.id
    @property
    def condition(self):
        """Return the signal condition configured for this guard."""
        return self._guard.condition
    def open(self):
        """Register the guard with the Agent and return the active handle."""
        self._runner.run(self._guard.open());return self
    def get_status(self):
        """Read the guard state, including any latched reason and retained observation."""
        return self._runner.run(self._guard.get_status())
    def reset(self):
        """Request a latch reset after the condition is safe. Interrupted work stays stopped."""
        return self._runner.run(self._guard.reset())
    def close(self):
        """Close the guard and wait for the Agent to finish its cleanup."""
        return self._runner.run(self._guard.close())
    def __enter__(self):return self.open()
    def __exit__(self,*exc):return self._runner.run(self._guard.__aexit__(*exc))
