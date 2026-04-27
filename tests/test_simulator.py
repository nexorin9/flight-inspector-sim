"""测试仿真运行器"""
import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.simulator.runner import SimulationRunner


class TestSimulationRunner:
    """测试仿真运行器"""

    def setup_method(self):
        """设置测试fixtures"""
        self.runner = SimulationRunner()

    def test_initialization(self):
        """测试初始化"""
        assert self.runner.config == {}
        assert self.runner.rules == []
        assert self.runner.environment is None

    def test_load_config(self):
        """测试加载配置"""
        config = {
            'sim_max_rounds': 10,
            'inspector_aggression': 'low',
            'hospital_initial_preparedness': 0.6
        }
        self.runner.load_config(config)

        assert self.runner.config['sim_max_rounds'] == 10
        assert self.runner.config['inspector_aggression'] == 'low'

    def test_load_rules(self):
        """测试加载规则"""
        rules = [
            {'id': 'rule_001', 'name': '测试规则', 'difficulty': 2},
            {'id': 'rule_002', 'name': '测试规则2', 'difficulty': 3}
        ]
        self.runner.load_rules(rules)

        assert len(self.runner.rules) == 2
        assert self.runner.rules[0]['id'] == 'rule_001'

    def test_initialize(self):
        """测试环境初始化"""
        config = {
            'sim_max_rounds': 5,
            'inspector_aggression': 'medium',
            'hospital_initial_preparedness': 0.5,
            'inspector_strategy': 'adaptive',
            'hospital_strategy': 'standard'
        }
        rules = [
            {'id': 'rule_001', 'name': '测试规则', 'difficulty': 2, 'evidence_type': '病历'},
            {'id': 'rule_002', 'name': '测试规则2', 'difficulty': 3, 'evidence_type': '费用清单'}
        ]

        self.runner.load_config(config)
        self.runner.load_rules(rules)
        self.runner.initialize()

        assert self.runner.environment is not None
        assert self.runner.hospital is not None
        assert self.runner.inspector is not None

    def test_run_simulation(self):
        """测试运行完整仿真"""
        config = {
            'sim_max_rounds': 5,
            'inspector_aggression': 'low',
            'hospital_initial_preparedness': 0.5,
            'inspector_strategy': 'random',
            'hospital_strategy': 'passive'
        }
        rules = [
            {'id': 'rule_001', 'name': '测试规则', 'difficulty': 2, 'evidence_type': '病历', 'related_violations': ['违规1']},
            {'id': 'rule_002', 'name': '测试规则2', 'difficulty': 3, 'evidence_type': '费用清单', 'related_violations': ['违规2']}
        ]

        self.runner.load_config(config)
        self.runner.load_rules(rules)
        self.runner.initialize()

        result = self.runner.run()

        # 验证结果结构
        assert 'total_rounds' in result
        assert 'violations_found' in result
        assert 'material_gaps' in result
        assert 'vulnerability_timeline' in result
        assert 'timeline' in result

        # 验证结果值
        assert result['total_rounds'] <= 5
        assert isinstance(result['violations_found'], list)
        assert isinstance(result['material_gaps'], list)

    def test_get_summary(self):
        """测试获取摘要"""
        config = {
            'sim_max_rounds': 3,
            'inspector_aggression': 'low',
            'hospital_initial_preparedness': 0.5,
            'inspector_strategy': 'random',
            'hospital_strategy': 'standard'
        }
        rules = [
            {'id': 'rule_001', 'name': '测试规则', 'difficulty': 2, 'evidence_type': '病历', 'related_violations': []}
        ]

        self.runner.load_config(config)
        self.runner.load_rules(rules)
        self.runner.initialize()
        self.runner.run()

        summary = self.runner.get_summary()

        assert 'total_rounds' in summary
        assert 'violations_found' in summary
        assert 'hospital_final_vulnerability' in summary