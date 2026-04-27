"""测试Agent基础行为"""
import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.agents.hospital import HospitalAgent
from src.agents.inspector import InspectorAgent


class TestHospitalAgent:
    """测试医院Agent"""

    def setup_method(self):
        """设置测试fixtures"""
        self.agent = HospitalAgent(
            name="测试医院",
            initial_preparedness=0.5,
            risk_detection_ability=0.7,
            strategy="standard"
        )

    def test_initialization(self):
        """测试初始化状态"""
        assert self.agent.name == "测试医院"
        assert self.agent.initial_preparedness == 0.5
        assert self.agent.strategy == "standard"

    def test_initialize_preparedness(self):
        """测试初始化完备度"""
        rule_ids = ["rule_001", "rule_002", "rule_003"]
        self.agent.initialize_preparedness(rule_ids)

        assert len(self.agent.material_preparedness) == 3
        for rule_id in rule_ids:
            assert rule_id in self.agent.material_preparedness
            assert self.agent.material_preparedness[rule_id] == 0.5

    def test_get_preparedness_for_rule(self):
        """测试获取特定规则完备度"""
        self.agent.initialize_preparedness(["rule_001"])
        prep = self.agent.get_preparedness_for_rule("rule_001")
        assert prep == 0.5

        # 测试不存在的规则
        prep = self.agent.get_preparedness_for_rule("nonexistent")
        assert prep == self.agent.initial_preparedness

    def test_receive_inspection(self):
        """测试接收检查"""
        self.agent.initialize_preparedness(["rule_001"])

        inspector_action = {
            "rule_id": "rule_001",
            "evidence_strength": 0.8,
            "violation_detected": True
        }

        response = self.agent.receive_inspection(inspector_action)

        assert response["rule_id"] == "rule_001"
        assert response["preparedness_before"] == 0.5
        assert response["evidence_strength"] == 0.8
        assert response["material_gap"] == 0.5

    def test_get_vulnerability_score(self):
        """测试风险暴露度计算"""
        self.agent.initialize_preparedness(["rule_001", "rule_002"])
        self.agent.material_preparedness["rule_001"] = 0.3
        self.agent.material_preparedness["rule_002"] = 0.7

        score = self.agent.get_vulnerability_score()
        assert 0 < score < 1
        assert score == 0.5  # (1-0.3 + 1-0.7) / 2 = 0.5

    def test_get_material_gaps(self):
        """测试材料缺口列表"""
        self.agent.initialize_preparedness(["rule_001", "rule_002"])
        self.agent.material_preparedness["rule_001"] = 0.3
        self.agent.material_preparedness["rule_002"] = 0.8

        gaps = self.agent.get_material_gaps()

        assert len(gaps) == 2
        # 应该按缺口大小排序
        assert gaps[0]["rule_id"] == "rule_001"
        assert gaps[0]["gap"] == 0.7


class TestInspectorAgent:
    """测试检查组Agent"""

    def setup_method(self):
        """设置测试fixtures"""
        self.agent = InspectorAgent(
            name="检查组",
            aggression="medium",
            strategy="adaptive"
        )

    def test_initialization(self):
        """测试初始化状态"""
        assert self.agent.name == "检查组"
        assert self.agent.aggression == "medium"
        assert self.agent.strategy == "adaptive"

    def test_investigation_depth(self):
        """测试追查深度"""
        agent_low = InspectorAgent(name="检查组", aggression="low")
        assert agent_low.investigation_depth == 1

        agent_high = InspectorAgent(name="检查组", aggression="high")
        assert agent_high.investigation_depth == 3

    def test_initialize_rules(self):
        """测试初始化规则"""
        rules = [
            {"id": "rule_001", "difficulty": 2},
            {"id": "rule_002", "difficulty": 4}
        ]
        self.agent.initialize_rules(rules)

        assert len(self.agent.prioritized_rules) == 2
        # 难度2的规则应该有更高的优先级
        assert self.agent.prioritized_rules["rule_001"] > self.agent.prioritized_rules["rule_002"]

    def test_select_target_random(self):
        """测试随机策略选择目标"""
        agent = InspectorAgent(name="检查组", strategy="random")
        agent.initialize_rules([
            {"id": "rule_001", "difficulty": 2},
            {"id": "rule_002", "difficulty": 4}
        ])

        # 创建mock的hospital_agent
        class MockHospital:
            def get_preparedness_for_rule(self, rule_id):
                return 0.5

        target = agent.select_target(MockHospital())
        assert target in ["rule_001", "rule_002"]

    def test_investigate(self):
        """测试追查功能"""
        agent = InspectorAgent(name="检查组", aggression="medium")
        rule_info = {
            "id": "rule_001",
            "name": "测试规则",
            "difficulty": 2,
            "evidence_type": "病历"
        }

        result = agent.investigate("rule_001", rule_info, 0.3)

        assert "rule_id" in result
        assert "violation_detected" in result
        assert "evidence_strength" in result
        assert result["rule_id"] == "rule_001"

    def test_escalate(self):
        """测试升级追查"""
        all_rules = [
            {"id": "rule_001", "evidence_type": "病历", "related_violations": ["违规1"]},
            {"id": "rule_002", "evidence_type": "病历", "related_violations": []},
            {"id": "rule_003", "evidence_type": "费用清单", "related_violations": []}
        ]

        escalated = self.agent.escalate("rule_001", all_rules)

        assert "rule_001" in escalated
        # 应该包含同类型的规则
        assert "rule_002" in escalated