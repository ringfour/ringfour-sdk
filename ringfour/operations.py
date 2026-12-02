"""Blocking facade with the same explicit lifetime as async operations."""
from typing import Generic,TypeVar
TResult=TypeVar('TResult');TProgress=TypeVar('TProgress')
class Operation(Generic[TResult,TProgress]):
    """Accepted work. Result waits and update streams do not acquire or cancel it."""
    def __init__(self,runner,operation):self._runner,self._operation=runner,operation
    @property
    def id(self):
        """Return the Agent-assigned operation ID."""
        return self._operation.id
    @property
    def snapshot(self):
        """Return the latest local state and progress without querying the Agent."""
        return self._operation.snapshot
    def get_status(self):
        """Query the Agent for the latest operation state and progress."""
        return self._runner.run(self._operation.get_status())
    def result(self,timeout=None):
        """Wait for the typed terminal result.

        Args:
            timeout: Maximum wait in seconds. None waits without a caller deadline.

        Raises:
            WaitTimeout: The wait elapsed. The operation may continue.
            OperationCancelled: The Agent reported a cancelled operation.
        """
        return self._runner.run(self._operation.result(timeout))
    def cancel(self):
        """Request cancellation and return a receipt. Check the terminal result for stopping evidence."""
        return self._runner.run(self._operation.cancel())
    def close(self):
        """Cancel unfinished work and join bounded cleanup. Repeated calls reuse the cleanup result."""
        return self._runner.run(self._operation.close())
    def updates(self):
        """Yield progress snapshots until a terminal state is observed.

        Closing this iterator leaves accepted work running.
        """
        iterator=self._operation.updates()
        try:
            while True:
                try:yield self._runner.run(anext(iterator))
                except StopAsyncIteration:return
        finally:self._runner.run(iterator.aclose())
    def __enter__(self):return self
    def __exit__(self,*exc):return self._runner.run(self._operation.__aexit__(*exc))
