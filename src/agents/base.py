"""Agent基类"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List


class Agent(ABC):
    """Agent基类，定义通用接口"""

    def __init__(self, name: str):
        self.name = name
        self._state: Dict[str, Any] = {}

    @abstractmethod
    def observe(self, observation: Any) -> None:
        """接收环境观察"""
        pass

    @abstractmethod
    def act(self) -> Any:
        """执行动作"""
        pass

    def get_state(self) -> Dict[str, Any]:
        """获取Agent状态"""
        return self._state.copy()

    def update_state(self, key: str, value: Any) -> None:
        """更新状态"""
        self._state[key] = value