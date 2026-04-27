"""医院策略模块"""
from typing import Any, Dict, List


class PassiveStrategy:
    """消极策略：只接受检查，不主动补材料"""

    @staticmethod
    def get_material_action(
        hospital_state: Dict[str, Any],
        round_num: int
    ) -> List[str]:
        """不主动补充材料"""
        return []


class StandardStrategy:
    """标准策略：被查后补充相关材料"""

    @staticmethod
    def get_material_action(
        hospital_state: Dict[str, Any],
        round_num: int
    ) -> List[str]:
        """补充被查过的规则材料"""
        inspected_rules = hospital_state.get("inspected_rules", [])
        return list(inspected_rules)


class AggressiveStrategy:
    """积极策略：主动识别高风险规则并提前准备"""

    @staticmethod
    def get_material_action(
        hospital_state: Dict[str, Any],
        round_num: int
    ) -> List[str]:
        """主动识别并补充高风险规则"""
        # 选择完备度低于0.7的规则进行补充
        low_prep_rules = []
        material_preparedness = hospital_state.get("material_preparedness", {})

        for rule_id, prep in material_preparedness.items():
            if prep < 0.7:
                low_prep_rules.append(rule_id)

        return low_prep_rules