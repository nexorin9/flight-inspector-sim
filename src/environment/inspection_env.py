"""多智能体环境类"""
from typing import Any, Dict, List, Optional, Tuple


class InspectionEnvironment:
    """仿真环境，管理检查组和医院的对弈状态"""

    def __init__(
        self,
        inspector,
        hospital,
        inspection_rules: List[Dict[str, Any]],
        max_rounds: int = 20
    ):
        self.inspector = inspector
        self.hospital = hospital
        self.inspection_rules = inspection_rules
        self.max_rounds = max_rounds

        # 状态
        self.current_round: int = 0
        self.violation_records: List[Dict[str, Any]] = []
        self.action_history: List[Dict[str, Any]] = []
        self.escalated_rules: set = set()

        # 规则映射
        self._rule_map: Dict[str, Dict[str, Any]] = {
            rule.get("id"): rule for rule in inspection_rules
        }

    def reset(self) -> None:
        """重置环境到初始状态"""
        self.current_round = 0
        self.violation_records = []
        self.action_history = []
        self.escalated_rules = set()

    def step(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """执行一回合（inspector先手，医院应手）"""
        self.current_round += 1

        # 1. 检查组选择目标
        target_rule_id = self.inspector.select_target(self.hospital)

        if target_rule_id is None:
            return {}, {}

        # 2. 检查组执行追查
        rule_info = self._rule_map.get(target_rule_id, {})
        hospital_prep = self.hospital.get_preparedness_for_rule(target_rule_id)

        inspector_result = self.inspector.investigate(
            target_rule_id,
            rule_info,
            hospital_prep
        )

        # 记录违规发现
        if inspector_result.get("violation_detected"):
            self.violation_records.append({
                "round": self.current_round,
                "rule_id": target_rule_id,
                "rule_name": rule_info.get("name", "未知"),
                "evidence_strength": inspector_result.get("evidence_strength", 0),
                "description": inspector_result.get("violation_description")
            })

            # 检查是否需要升级追查
            if inspector_result.get("evidence_strength", 0) > 0.6:
                escalated = self.inspector.escalate(target_rule_id, self.inspection_rules)
                for rid in escalated:
                    self.escalated_rules.add(rid)

        # 3. 医院接收检查并应对
        hospital_response = self.hospital.receive_inspection(inspector_result)
        hospital_action = self.hospital.act()

        # 4. 记录动作历史
        round_record = {
            "round": self.current_round,
            "inspector_action": inspector_result,
            "hospital_response": hospital_response,
            "hospital_action": hospital_action,
            "target_rule_id": target_rule_id
        }
        self.action_history.append(round_record)

        # 5. 环境通知各方观察
        self.inspector.observe({
            "round": self.current_round,
            "rule_id": target_rule_id,
            "violation_detected": inspector_result.get("violation_detected", False),
            "hospital_preparedness": hospital_prep
        })

        self.hospital.observe({
            "round": self.current_round,
            "inspected_rule": target_rule_id,
            "violation_detected": inspector_result.get("violation_detected", False)
        })

        return inspector_result, hospital_response

    def get_state(self) -> Dict[str, Any]:
        """返回环境快照"""
        return {
            "current_round": self.current_round,
            "max_rounds": self.max_rounds,
            "violations_found": len(self.violation_records),
            "escalated_rules": list(self.escalated_rules),
            "hospital_vulnerability": self.hospital.get_vulnerability_score(),
            "inspector_investigations": self.inspector.get_investigation_count()
        }

    def is_terminal(self) -> bool:
        """判断是否结束"""
        # 回合耗尽
        if self.current_round >= self.max_rounds:
            return True

        # 检查组已发现足够多违规（风险阈值）
        if len(self.violation_records) >= 5:
            total_evidence = sum(v.get("evidence_strength", 0) for v in self.violation_records)
            if total_evidence >= 3.0:
                return True

        return False

    def get_violation_records(self) -> List[Dict[str, Any]]:
        """获取所有违规记录"""
        return self.violation_records.copy()

    def get_timeline(self) -> List[Dict[str, Any]]:
        """获取动作时间线"""
        return self.action_history.copy()

    def get_rule_map(self) -> Dict[str, Dict[str, Any]]:
        """获取规则映射"""
        return self._rule_map.copy()