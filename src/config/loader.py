"""配置加载器"""
import os
from typing import Any, Dict, List
import yaml


class ConfigLoader:
    """负责从配置文件读取仿真参数和飞检规则"""

    def __init__(self, config_path: str = None, rules_path: str = None):
        self.config_path = config_path
        self.rules_path = rules_path
        self._config: Dict[str, Any] = {}
        self._rules: List[Dict[str, Any]] = []

    def load_simulation_config(self, config_path: str = None) -> Dict[str, Any]:
        """加载仿真配置"""
        path = config_path or self.config_path
        if not path or not os.path.exists(path):
            return self._get_default_config()

        with open(path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f) or {}

        return self._config

    def load_inspection_rules(self, rules_path: str = None) -> List[Dict[str, Any]]:
        """加载飞检规则库"""
        path = rules_path or self.rules_path
        if not path or not os.path.exists(path):
            return []

        with open(path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or {}

        self._rules = data.get('inspection_rules', [])
        return self._rules

    def validate(self) -> bool:
        """校验配置合法性"""
        # 检查回合数
        max_rounds = self._config.get('sim_max_rounds', 20)
        if not isinstance(max_rounds, int) or max_rounds < 1 or max_rounds > 100:
            raise ValueError("sim_max_rounds must be an integer between 1 and 100")

        # 检查攻击强度
        aggression = self._config.get('inspector_aggression', 'medium')
        if aggression not in ['low', 'medium', 'high']:
            raise ValueError("inspector_aggression must be low/medium/high")

        # 检查医院初始完备度
        prep = self._config.get('hospital_initial_preparedness', 0.5)
        if not isinstance(prep, (int, float)) or prep < 0 or prep > 1:
            raise ValueError("hospital_initial_preparedness must be a number between 0 and 1")

        # 检查策略
        inspector_strategy = self._config.get('inspector_strategy', 'adaptive')
        if inspector_strategy not in ['random', 'history_weighted', 'adaptive']:
            raise ValueError("inspector_strategy must be random/history_weighted/adaptive")

        hospital_strategy = self._config.get('hospital_strategy', 'standard')
        if hospital_strategy not in ['passive', 'standard', 'aggressive']:
            raise ValueError("hospital_strategy must be passive/standard/aggressive")

        return True

    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            'sim_max_rounds': 20,
            'random_seed': None,
            'hospital_initial_preparedness': 0.5,
            'inspector_aggression': 'medium',
            'inspector_strategy': 'adaptive',
            'hospital_strategy': 'standard',
            'hospital_name': '示例医院',
            'output_format': 'both',
            'output_dir': 'reports/demo',
            'debug_mode': False
        }

    def get_config(self) -> Dict[str, Any]:
        """获取当前配置"""
        return self._config.copy()

    def get_rules(self) -> List[Dict[str, Any]]:
        """获取当前规则"""
        return self._rules.copy()