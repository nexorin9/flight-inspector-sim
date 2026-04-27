# 医保飞检应对仿真推演器

多智能体仿真工具，模拟医保飞行检查场景，用于医务科日常演练和迎检准备。

## 项目简介

本工具通过多智能体对弈模拟医保飞行检查场景：
- **检查组 Agent**：模拟飞检人员的追查策略
- **医院 Agent**：模拟医院的应对和材料准备

输出风险报告和材料准备清单，帮助医院提前发现薄弱环节。

## 功能特性

- 多智能体仿真环境（检查组 vs 医院）
- 3种检查组策略：随机抽查、历史加权、智能探测
- 3种医院策略：消极应对、标准应对、积极应对
- 文本报告和HTML可视化报告
- 可配置的飞检规则知识库
- 回合制仿真，记录完整动作历史

## 目录结构

```
flight-inspector-sim/
├── data/                    # 配置文件和规则库
│   ├── config.yaml          # 仿真参数配置
│   ├── inspection_rules.yaml # 飞检规则库
│   └── example_hospital_profile.yaml # 示例医院配置
├── templates/               # 报告模板
│   └── report_template.html # HTML报告模板
├── src/                     # 源代码
│   ├── agents/              # Agent类
│   ├── environment/         # 仿真环境
│   ├── simulator/          # 仿真运行器
│   ├── strategies/         # 策略模块
│   ├── config/             # 配置加载器
│   ├── reports/            # 报告生成器
│   └── cli.py              # 命令行入口
├── tests/                   # 测试用例
├── requirements.txt         # Python依赖
├── pyproject.toml          # 项目配置
└── README.md
```

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行演示

```bash
python -m src.cli --format both --output reports/demo
```

### 查看帮助

```bash
python -m src.cli --help
```

## 配置说明

### 仿真参数 (data/config.yaml)

| 参数 | 说明 | 默认值 |
|------|------|--------|
| sim_max_rounds | 最大仿真回合数 | 20 |
| random_seed | 随机种子（None为随机） | None |
| hospital_initial_preparedness | 医院初始材料完备度 | 0.5 |
| inspector_aggression | 检查组攻击强度 | 中 |

### 飞检规则库 (data/inspection_rules.yaml)

每条规则包含：
- `id`: 规则唯一标识
- `name`: 规则名称
- `description`: 规则描述
- `evidence_type`: 证据类型（病历/费用清单/医嘱）
- `difficulty`: 发现难度（1-5）

## 报告解读

### 文本报告

- 回合时间线：每回合的检查和应对动作
- 违规发现汇总：被发现的违规项及证据强度
- 材料缺口清单：需要补充的材料项
- 风险评分变化：随时间推移的风险暴露程度

### HTML报告

包含交互式图表：
- 违规发现柱状图
- 材料缺口雷达图
- 风险趋势折线图

## 技术架构

- **Python 3.10+**
- **Agent框架**：自定义多智能体系统
- **策略引擎**：可扩展的策略模式
- **报告生成**：Jinja2模板 + Chart.js可视化

## 许可证

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
