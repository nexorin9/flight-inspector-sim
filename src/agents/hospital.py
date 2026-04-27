"""医院Agent类"""
from typing import Any, Dict, List, Optional
from .base import Agent


class HospitalAgent(Agent):
    """医院Agent，模拟医院的应对和材料准备行为"""

    def __init__(
        self,
        name: str,
        initial_preparedness: float = 0.5,
        risk_detection_ability: float = 0.7,
        strategy: str = "standard"
    ):
        super().__init__(name)
        self.strategy = strategy  # passive / standard / aggressive
        self.risk_detection_ability = risk_detection_ability  # 0-1
        self.material_preparedness: Dict[str, float] = {}  # rule_id -> preparedness (0-1)
        self.initial_preparedness = initial_preparedness
        self._history: List[Dict[str, Any]] = []
        self._inspected_rules: set = set()

    def initialize_preparedness(self, rule_ids: List[str]) -> None:
        """初始化各规则的完备度"""
        for rule_id in rule_ids:
            self.material_preparedness[rule_id] = self.initial_preparedness

    def observe(self, observation: Any) -> None:
        """接收检查组的动作"""
        if isinstance(observation, dict):
            self._history.append(observation.copy())
            if "inspected_rule" in observation:
                self._inspected_rules.add(observation["inspected_rule"])

    def act(self) -> Dict[str, Any]:
        """根据策略执行动作"""
        if self.strategy == "passive":
            return self._passive_action()
        elif self.strategy == "aggressive":
            return self._aggressive_action()
        else:  # standard
            return self._standard_action()

    def _passive_action(self) -> Dict[str, Any]:
        """消极策略：不主动补充材料"""
        return {
            "action": "no_preparation",
            "materials_supplemented": []
        }

    def _standard_action(self) -> Dict[str, Any]:
        """标准策略：被查后补充相关材料"""
        materials = []
        for rule_id in self._inspected_rules:
            if rule_id in self.material_preparedness:
                # 补充被查过的规则材料
                gap = 1.0 - self.material_preparedness[rule_id]
                self.material_preparedness[rule_id] = min(1.0, self.material_preparedness[rule_id] + 0.2)
                materials.append(rule_id)

        return {
            "action": "supplement_inspected",
            "materials_supplemented": materials
        }

    def _aggressive_action(self) -> Dict[str, Any]:
        """积极策略：主动识别高风险规则并提前准备"""
        materials = []
        for rule_id, prep in self.material_preparedness.items():
            if prep < 0.7:  # 完备度低于0.7视为高风险
                self.material_preparedness[rule_id] = min(1.0, prep + 0.25)
                materials.append(rule_id)

        return {
            "action": "proactive_preparation",
            "materials_supplemented": materials
        }

    def receive_inspection(self, inspector_action: Dict[str, Any]) -> Dict[str, Any]:
        """接收检查组动作，返回应对结果"""
        rule_id = inspector_action.get("rule_id")
        evidence_strength = inspector_action.get("evidence_strength", 0)

        if rule_id in self.material_preparedness:
            preparedness = self.material_preparedness[rule_id]
        else:
            preparedness = self.initial_preparedness

        # 计算材料缺口
        material_gap = max(0, 1 - preparedness)

        # 计算被发现的违规强度
        violation_detected = evidence_strength > (1 - preparedness)

        return {
            "rule_id": rule_id,
            "preparedness_before": preparedness,
            "evidence_strength": evidence_strength,
            "violation_detected": violation_detected,
            "material_gap": material_gap
        }

    def get_vulnerability_score(self) -> float:
        """计算当前风险暴露程度"""
        if not self.material_preparedness:
            return 0.0

        total_gap = 0.0
        for rule_id, prep in self.material_preparedness.items():
            total_gap += (1 - prep)

        avg_gap = total_gap / len(self.material_preparedness) if self.material_preparedness else 0
        return min(1.0, avg_gap)

    def get_preparedness_for_rule(self, rule_id: str) -> float:
        """获取特定规则的完备度"""
        return self.material_preparedness.get(rule_id, self.initial_preparedness)

    def get_material_gaps(self) -> List[Dict[str, Any]]:
        """获取材料缺口列表（按缺口大小排序）"""
        gaps = []
        for rule_id, prep in self.material_preparedness.items():
            if prep < 1.0:
                gaps.append({
                    "rule_id": rule_id,
                    "gap": 1 - prep,
                    "preparedness": prep
                })
        gaps.sort(key=lambda x: x["gap"], reverse=True)
        return gaps