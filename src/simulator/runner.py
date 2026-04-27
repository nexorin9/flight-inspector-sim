"""仿真运行器"""
from typing import Any, Dict, List, Optional
from ..agents.hospital import HospitalAgent
from ..agents.inspector import InspectorAgent
from ..environment.inspection_env import InspectionEnvironment


class SimulationRunner:
    """管理整个仿真生命周期"""

    def __init__(self):
        self.config: Dict[str, Any] = {}
        self.rules: List[Dict[str, Any]] = []
        self.environment: Optional[InspectionEnvironment] = None
        self.inspector: Optional[InspectorAgent] = None
        self.hospital: Optional[HospitalAgent] = None

    def load_config(self, config: Dict[str, Any]) -> None:
        """加载仿真配置"""
        self.config = config

    def load_rules(self, rules: List[Dict[str, Any]]) -> None:
        """加载飞检规则库"""
        self.rules = rules

    def initialize(self) -> None:
        """初始化环境和Agent"""
        # 创建医院Agent
        self.hospital = HospitalAgent(
            name="医院Agent",
            initial_preparedness=self.config.get("hospital_initial_preparedness", 0.5),
            risk_detection_ability=0.7,
            strategy=self.config.get("hospital_strategy", "standard")
        )

        # 初始化医院对各规则的完备度
        rule_ids = [rule.get("id") for rule in self.rules]
        self.hospital.initialize_preparedness(rule_ids)

        # 创建检查组Agent
        self.inspector = InspectorAgent(
            name="检查组Agent",
            aggression=self.config.get("inspector_aggression", "medium"),
            strategy=self.config.get("inspector_strategy", "adaptive")
        )

        # 初始化检查组的规则
        self.inspector.initialize_rules(self.rules)

        # 创建环境
        self.environment = InspectionEnvironment(
            inspector=self.inspector,
            hospital=self.hospital,
            inspection_rules=self.rules,
            max_rounds=self.config.get("sim_max_rounds", 20)
        )

    def run(self) -> Dict[str, Any]:
        """执行主循环"""
        if self.environment is None:
            raise RuntimeError("Environment not initialized. Call initialize() first.")

        # 重置环境
        self.environment.reset()

        # 执行回合直到结束
        while not self.environment.is_terminal():
            self.environment.step()

        # 返回结果摘要
        return self.get_summary()

    def get_summary(self) -> Dict[str, Any]:
        """返回仿真结果摘要"""
        if self.environment is None:
            return {}

        violation_records = self.environment.get_violation_records()
        timeline = self.environment.get_timeline()

        # 计算材料缺口排序
        material_gaps = self.hospital.get_material_gaps()

        # 计算风险评分时间线
        vulnerability_timeline = []
        for record in timeline:
            state = {
                "round": record.get("round"),
                "vulnerability": self.environment.get_state().get("hospital_vulnerability", 0)
            }
            vulnerability_timeline.append(state)

        # 汇总发现的违规
        violations_summary = []
        for v in violation_records:
            violations_summary.append({
                "rule_id": v.get("rule_id"),
                "rule_name": v.get("rule_name"),
                "evidence_strength": v.get("evidence_strength", 0),
                "description": v.get("description"),
                "round": v.get("round")
            })

        return {
            "total_rounds": self.environment.current_round,
            "violations_found": violations_summary,
            "violation_count": len(violation_records),
            "material_gaps": material_gaps,
            "vulnerability_timeline": vulnerability_timeline,
            "hospital_final_vulnerability": self.hospital.get_vulnerability_score(),
            "timeline": timeline
        }