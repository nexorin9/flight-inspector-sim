# Medical Insurance Flight Inspection Simulator

Multi-agent simulation tool for simulating medical insurance flight inspection scenarios, used for daily drills and preparation by medical departments.

## Project Overview

This tool simulates medical insurance flight inspection scenarios through multi-agent gameplay:
- **Inspector Agent**: Simulates the investigation strategy of flight inspection personnel
- **Hospital Agent**: Simulates hospital responses and material preparation

Outputs risk reports and material preparation checklists to help hospitals identify weaknesses in advance.

## Features

- Multi-agent simulation environment (Inspector vs Hospital)
- 3 Inspector strategies: Random, History-Weighted, Adaptive
- 3 Hospital strategies: Passive, Standard, Aggressive
- Text reports and HTML visualization reports
- Configurable inspection rules knowledge base
- Turn-based simulation with complete action history

## Directory Structure

```
flight-inspector-sim/
├── data/                    # Configuration files and rules
│   ├── config.yaml          # Simulation parameters
│   ├── inspection_rules.yaml # Inspection rules
│   └── example_hospital_profile.yaml # Sample hospital config
├── templates/               # Report templates
│   └── report_template.html # HTML report template
├── src/                     # Source code
│   ├── agents/              # Agent classes
│   ├── environment/         # Simulation environment
│   ├── simulator/           # Simulation runner
│   ├── strategies/          # Strategy modules
│   ├── config/              # Configuration loader
│   ├── reports/             # Report generators
│   └── cli.py               # CLI entry point
├── tests/                   # Test cases
├── requirements.txt         # Python dependencies
├── pyproject.toml           # Project configuration
└── README.md
```

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Demo

```bash
python -m src.cli --format both --output reports/demo
```

### View Help

```bash
python -m src.cli --help
```

## Configuration

### Simulation Parameters (data/config.yaml)

| Parameter | Description | Default |
|-----------|-------------|---------|
| sim_max_rounds | Maximum simulation rounds | 20 |
| random_seed | Random seed (None for random) | None |
| hospital_initial_preparedness | Initial material preparedness | 0.5 |
| inspector_aggression | Inspector aggression level | medium |

### Inspection Rules (data/inspection_rules.yaml)

Each rule contains:
- `id`: Rule identifier
- `name`: Rule name
- `description`: Rule description
- `evidence_type`: Evidence type (medical record/billing list/order)
- `difficulty`: Discovery difficulty (1-5)

## Report Interpretation

### Text Report

- Turn timeline: Inspection and response actions per turn
- Violation summary: Detected violations and evidence strength
- Material gap list: Items needing supplementation
- Risk score changes: Risk exposure over time

### HTML Report

Interactive charts:
- Violation discovery bar chart
- Material gap radar chart
- Risk trend line chart

## Technical Stack

- **Python 3.10+**
- **Agent Framework**: Custom multi-agent system
- **Strategy Engine**: Extensible strategy pattern
- **Report Generation**: Jinja2 templates + Chart.js visualization

## License

MIT License

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
