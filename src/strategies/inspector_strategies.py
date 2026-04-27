"""检查组策略模块"""
from typing import Any, Dict, List, Optional


class RandomStrategy:
    """随机抽查策略：均匀分布选择规则"""

    @staticmethod
    def select_target(
        environment_state: Dict[str, Any],
        hospital_agent: Any,
        rules: List[Dict[str, Any]]
    ) -> Optional[str]:
        """均匀随机选择规则"""
        import random
        if not rules:
            return None
        rule_ids = [r.get("id") for r in rules if r.get("id")]
        return random.choice(rule_ids)


class HistoryWeightedStrategy:
    """历史加权策略：优先查历史违规多的项目"""

    @staticmethod
    def select_target(
        environment_state: Dict[str, Any],
        hospital_agent: Any,
        rules: List[Dict[str, Any]]
    ) -> Optional[str]:
        """按历史违规频率加权选择"""
        if not rules:
            return None

        rule_weights = {}
        for rule in rules:
            rule_id = rule.get("id")
            difficulty = rule.get("difficulty", 3)
            # 基础权重：难度越低权重越高
            base_weight = 1.0 / difficulty

            # 检查该规则是否在违规历史中
            violations_found = environment_state.get("violations_found", [])
            rule_violation_count = sum(
                1 for v in violations_found if v.get("rule_id") == rule_id
            )
            rule_weights[rule_id] = base_weight + rule_violation_count * 0.3

        return max(rule_weights, key=rule_weights.get) if rule_weights else None


class AdaptiveStrategy:
    """智能探测策略：根据医院材料完备度动态调整"""

    @staticmethod
    def select_target(
        environment_state: Dict[str, Any],
        hospital_agent: Any,
        rules: List[Dict[str, Any]]
    ) -> Optional[str]:
        """选择最容易发现违规的规则"""
        if not rules:
            return None

        best_rule = None
        best_score = -1

        for rule in rules:
            rule_id = rule.get("id")
            difficulty = rule.get("difficulty", 3)
            base_priority = 1.0 / difficulty

            # 获取医院对该规则的完备度
            preparedness = hospital_agent.get_preparedness_for_rule(rule_id)

            # 完备度越低，发现违规的可能性越高
            # 综合考虑：discovery_likelihood = (1-prep) * base_priority
            discovery_likelihood = (1 - preparedness) * base_priority

            if discovery_likelihood > best_score:
                best_score = discovery_likelihood
                best_rule = rule_id

        return best_rule