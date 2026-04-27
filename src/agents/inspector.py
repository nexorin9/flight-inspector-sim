"""检查组Agent类"""
from typing import Any, Dict, List, Optional
from .base import Agent


class InspectorAgent(Agent):
    """检查组Agent，模拟飞检人员的追查策略"""

    def __init__(
        self,
        name: str,
        aggression: str = "medium",  # low / medium / high
        strategy: str = "adaptive"   # random / history_weighted / adaptive
    ):
        super().__init__(name)
        self.aggression = aggression  # 攻击强度
        self.strategy = strategy       # 追查策略

        # 追查配置
        self.investigation_depth = self._get_investigation_depth()
        self.investigation_scope = self._get_investigation_scope()

        # 状态
        self.violations_found: List[Dict[str, Any]] = []
        self.investigation_history: List[Dict[str, Any]] = []
        self.prioritized_rules: Dict[str, float] = {}  # rule_id -> priority

    def _get_investigation_depth(self) -> int:
        """根据攻击强度确定追查深度"""
        depths = {"low": 1, "medium": 2, "high": 3}
        return depths.get(self.aggression, 2)

    def _get_investigation_scope(self) -> int:
        """根据攻击强度确定追查范围"""
        scopes = {"low": 1, "medium": 2, "high": 4}
        return scopes.get(self.aggression, 2)

    def initialize_rules(self, rules: List[Dict[str, Any]]) -> None:
        """初始化规则列表"""
        for rule in rules:
            rule_id = rule.get("id")
            difficulty = rule.get("difficulty", 3)
            # 初始化优先级（难度越低优先级越高）
            self.prioritized_rules[rule_id] = 1.0 / difficulty

    def observe(self, observation: Any) -> None:
        """记录观察结果"""
        if isinstance(observation, dict):
            self.investigation_history.append(observation.copy())

    def act(self) -> Dict[str, Any]:
        """执行追查动作（由环境调用）"""
        return {}

    def select_target(self, hospital_agent: Any) -> Optional[str]:
        """从规则库选择追查项"""
        if not self.prioritized_rules:
            return None

        if self.strategy == "random":
            import random
            return random.choice(list(self.prioritized_rules.keys()))

        elif self.strategy == "history_weighted":
            # 按历史违规频率加权
            weighted = self.prioritized_rules.copy()
            for rule_id in self.violations_found:
                if rule_id in weighted:
                    weighted[rule_id] += 0.3
            return max(weighted, key=weighted.get)

        else:  # adaptive
            # 根据医院材料完备度选择最容易发现违规的规则
            best_rule = None
            best_score = -1

            for rule_id, base_priority in self.prioritized_rules.items():
                preparedness = hospital_agent.get_preparedness_for_rule(rule_id)
                # 完备度越低，发现违规的可能性越高
                discovery_likelihood = (1 - preparedness) * base_priority
                if discovery_likelihood > best_score:
                    best_score = discovery_likelihood
                    best_rule = rule_id

            return best_rule

    def investigate(
        self,
        rule_id: str,
        rule_info: Dict[str, Any],
        hospital_preparedness: float
    ) -> Dict[str, Any]:
        """模拟追查，返回追查结果"""
        difficulty = rule_info.get("difficulty", 3)
        evidence_type = rule_info.get("evidence_type", "unknown")

        # 计算发现违规的概率
        base_discovery_rate = 1.0 / difficulty

        # 考虑医院完备度
        discovery_prob = base_discovery_rate * (1 - hospital_preparedness * 0.5)

        # 考虑攻击强度
        if self.aggression == "high":
            discovery_prob *= 1.3
        elif self.aggression == "low":
            discovery_prob *= 0.7

        import random
        violation_detected = random.random() < discovery_prob

        if violation_detected:
            # 生成证据强度
            evidence_strength = min(1.0, hospital_preparedness * 0.3 + random.random() * 0.5)
            violation_desc = self._generate_violation_description(rule_info)
        else:
            evidence_strength = 0.0
            violation_desc = None

        result = {
            "rule_id": rule_id,
            "violation_detected": violation_detected,
            "evidence_strength": evidence_strength,
            "violation_description": violation_desc,
            "evidence_type": evidence_type
        }

        if violation_detected:
            self.violations_found.append(rule_id)

        return result

    def _generate_violation_description(self, rule_info: Dict[str, Any]) -> str:
        """生成违规描述"""
        name = rule_info.get("name", "未知违规")
        related = rule_info.get("related_violations", [])
        if related:
            return f"发现{name}相关问题：{related[0]}"
        return f"发现{name}相关问题"

    def escalate(self, rule_id: str, all_rules: List[Dict[str, Any]]) -> List[str]:
        """在关键违规被发现后，扩大追查范围到关联规则"""
        # 查找关联规则
        target_rule = None
        for rule in all_rules:
            if rule.get("id") == rule_id:
                target_rule = rule
                break

        if not target_rule:
            return []

        escalated = [rule_id]

        # 查找相似或关联的规则（同一evidence_type或related_violations）
        related_violations = target_rule.get("related_violations", [])

        for rule in all_rules:
            if rule.get("id") == rule_id:
                continue
            # 查找同类型或有关联的规则
            if rule.get("evidence_type") == target_rule.get("evidence_type"):
                escalated.append(rule.get("id"))
            elif any(v in rule.get("related_violations", []) for v in related_violations):
                escalated.append(rule.get("id"))

        return escalated[:self.investigation_scope + 1]

    def get_violations_summary(self) -> List[Dict[str, Any]]:
        """获取违规发现汇总"""
        return self.violations_found.copy()

    def get_investigation_count(self) -> int:
        """获取已追查次数"""
        return len(self.investigation_history)