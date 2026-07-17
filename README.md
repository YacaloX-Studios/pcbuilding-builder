# pcbuilding-builder

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Automated PC build generator with budget allocation pipeline.

## Installation

```bash
pip install -e ".[dev]"
```

## Usage

```python
from pcbuilding_builder.generator import BuildGenerator
from pcbuilding_builder.budget import BudgetProfile

gen = BuildGenerator()
build = gen.generate(budget_cop=5_000_000, profile=BudgetProfile.GAMING)

for comp in build.components:
    print(f"{comp.name} - ${comp.price_cop:,.0f}")
```

## License

MIT — YacaloX Studios 2025
