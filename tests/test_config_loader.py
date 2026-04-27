"""测试配置加载器"""
import os
import sys
import pytest

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.loader import ConfigLoader


class TestConfigLoader:
    """测试配置加载器"""

    def setup_method(self):
        """设置测试fixtures"""
        self.loader = ConfigLoader()

    def test_default_config(self):
        """测试默认配置"""
        config = self.loader._get_default_config()
        assert config['sim_max_rounds'] == 20
        assert config['inspector_aggression'] == 'medium'
        assert config['hospital_strategy'] == 'standard'

    def test_load_config_file(self):
        """测试加载配置文件"""
        # 使用实际存在的配置文件
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'data', 'config.yaml'
        )
        if os.path.exists(config_path):
            config = self.loader.load_simulation_config(config_path)
            assert 'sim_max_rounds' in config

    def test_load_rules_file(self):
        """测试加载规则库"""
        rules_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'data', 'inspection_rules.yaml'
        )
        if os.path.exists(rules_path):
            rules = self.loader.load_inspection_rules(rules_path)
            assert isinstance(rules, list)
            if rules:
                assert 'id' in rules[0]

    def test_validate_valid_config(self):
        """测试验证合法配置"""
        self.loader._config = {
            'sim_max_rounds': 20,
            'inspector_aggression': 'medium',
            'hospital_initial_preparedness': 0.5,
            'inspector_strategy': 'adaptive',
            'hospital_strategy': 'standard'
        }
        assert self.loader.validate() is True

    def test_validate_invalid_aggression(self):
        """测试验证非法攻击强度"""
        self.loader._config = {
            'sim_max_rounds': 20,
            'inspector_aggression': 'invalid',
            'hospital_initial_preparedness': 0.5
        }
        with pytest.raises(ValueError, match="inspector_aggression must be"):
            self.loader.validate()

    def test_validate_invalid_preparedness(self):
        """测试验证非法完备度"""
        self.loader._config = {
            'sim_max_rounds': 20,
            'inspector_aggression': 'medium',
            'hospital_initial_preparedness': 1.5
        }
        with pytest.raises(ValueError, match="hospital_initial_preparedness must be"):
            self.loader.validate()

    def test_validate_invalid_rounds(self):
        """测试验证非法回合数"""
        self.loader._config = {
            'sim_max_rounds': -5,
            'inspector_aggression': 'medium'
        }
        with pytest.raises(ValueError, match="sim_max_rounds must be"):
            self.loader.validate()

    def test_get_config(self):
        """测试获取配置"""
        self.loader._config = {'test_key': 'test_value'}
        config = self.loader.get_config()
        assert config['test_key'] == 'test_value'

    def test_get_rules(self):
        """测试获取规则"""
        self.loader._rules = [{'id': 'rule1'}, {'id': 'rule2'}]
        rules = self.loader.get_rules()
        assert len(rules) == 2