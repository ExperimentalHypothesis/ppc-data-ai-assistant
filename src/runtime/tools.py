from abc import ABC, abstractmethod
from typing import Any, Dict, List


class ToolExecutor(ABC):
    @abstractmethod
    def can_handle(self, event) -> bool:
        pass
    
    @abstractmethod
    def execute(self, event, context: Dict[str, Any]) -> List:
        pass


class ToolRegistry:
    def __init__(self):
        self._executors: List[ToolExecutor] = []
    
    def register(self, executor: ToolExecutor):
        self._executors.append(executor)
    
    def execute_tool(self, event, context: Dict[str, Any]) -> List:
        for executor in self._executors:
            if executor.can_handle(event):
                return executor.execute(event, context)
        return []