"""命令行入口"""
import argparse
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.loader import ConfigLoader
from src.simulator.runner import SimulationRunner
from src.reports.text_reporter import TextReporter
from src.reports.html_reporter import HTMLReporter


def main():
    parser = argparse.ArgumentParser(
        description='医保飞检应对仿真推演器',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--config',
        default='data/config.yaml',
        help='配置文件路径 (默认: data/config.yaml)'
    )
    parser.add_argument(
        '--rules',
        default='data/inspection_rules.yaml',
        help='飞检规则库路径 (默认: data/inspection_rules.yaml)'
    )
    parser.add_argument(
        '--output',
        default='reports/demo',
        help='输出目录 (默认: reports/demo)'
    )
    parser.add_argument(
        '--format',
        choices=['html', 'text', 'both'],
        default='both',
        help='输出格式 (默认: both)'
    )
    parser.add_argument(
        '--inspector-strategy',
        choices=['random', 'history_weighted', 'adaptive'],
        default='adaptive',
        help='检查组策略 (默认: adaptive)'
    )
    parser.add_argument(
        '--hospital-strategy',
        choices=['passive', 'standard', 'aggressive'],
        default='standard',
        help='医院策略 (默认: standard)'
    )
    parser.add_argument(
        '--rounds',
        type=int,
        default=20,
        help='最大回合数 (默认: 20)'
    )
    parser.add_argument(
        '--aggression',
        choices=['low', 'medium', 'high'],
        default='medium',
        help='检查组攻击强度 (默认: medium)'
    )

    args = parser.parse_args()

    # 转换相对路径为绝对路径
    if not os.path.isabs(args.config):
        args.config = os.path.join(os.getcwd(), args.config)
    if not os.path.isabs(args.rules):
        args.rules = os.path.join(os.getcwd(), args.rules)
    if not os.path.isabs(args.output):
        args.output = os.path.join(os.getcwd(), args.output)

    print("=" * 60)
    print("医保飞检应对仿真推演器")
    print("=" * 60)

    # 加载配置
    print(f"\n加载配置: {args.config}")
    config_loader = ConfigLoader(config_path=args.config, rules_path=args.rules)
    config = config_loader.load_simulation_config()
    rules = config_loader.load_inspection_rules()

    if not rules:
        print("错误: 未找到飞检规则库")
        return 1

    # 覆盖配置中的参数
    config['sim_max_rounds'] = args.rounds
    config['inspector_strategy'] = args.inspector_strategy
    config['hospital_strategy'] = args.hospital_strategy
    config['inspector_aggression'] = args.aggression

    # 验证配置
    try:
        config_loader.validate()
        print("配置验证通过")
    except ValueError as e:
        print(f"配置验证失败: {e}")
        return 1

    print(f"\n飞检规则数量: {len(rules)}")
    print(f"最大回合数: {args.rounds}")
    print(f"检查组策略: {args.inspector_strategy}")
    print(f"医院策略: {args.hospital_strategy}")
    print(f"攻击强度: {args.aggression}")

    # 初始化仿真器
    print("\n初始化仿真环境...")
    runner = SimulationRunner()
    runner.load_config(config)
    runner.load_rules(rules)
    runner.initialize()

    # 运行仿真
    print("\n开始仿真...")
    print("-" * 60)

    result = runner.run()

    print("\n仿真完成!")
    print("-" * 60)

    # 生成报告
    print("\n生成报告...")

    os.makedirs(args.output, exist_ok=True)

    text_reporter = TextReporter()

    if args.format in ['text', 'both']:
        # 生成文本报告
        text_path = os.path.join(args.output, 'simulation_report.txt')
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write(text_reporter.format_summary(result))
            f.write(text_reporter.format_timeline(result.get('timeline', [])))
        print(f"文本报告: {text_path}")

    if args.format in ['html', 'both']:
        # 生成HTML报告
        html_reporter = HTMLReporter()
        html_path = os.path.join(args.output, 'simulation_report.html')
        html_reporter.render(result, html_path, os.path.join(os.path.dirname(__file__), '..', 'templates', 'report_template.html'))
        print(f"HTML报告: {html_path}")

    # 打印摘要
    print("\n" + "=" * 60)
    print("仿真结果摘要")
    print("=" * 60)
    print(f"总回合数: {result.get('total_rounds', 0)}")
    print(f"发现违规数: {result.get('violation_count', 0)}")
    print(f"最终风险暴露度: {result.get('hospital_final_vulnerability', 0):.2%}")
    print("=" * 60)

    return 0


if __name__ == '__main__':
    sys.exit(main())