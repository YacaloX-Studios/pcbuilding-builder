"""Budget allocation presets and logic."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from pcbuilding_core.enums.categories import ComponentCategory


class BudgetProfile(Enum):
    GAMING = "gaming"
    PRODUCTIVITY = "productivity"
    STREAMING = "streaming"
    BALANCED = "balanced"
    BUDGET = "budget"


@dataclass
class BudgetAllocation:
    """Defines budget split percentages per category."""

    profile: BudgetProfile
    allocations: dict[ComponentCategory, float]  # category -> percentage (0.0-1.0)
    description: str = ""

    @property
    def total_pct(self) -> float:
        return sum(self.allocations.values())

    def is_valid(self) -> bool:
        return abs(self.total_pct - 1.0) < 0.01

    def get_amount(self, category: ComponentCategory, total_budget: float) -> float:
        pct = self.allocations.get(category, 0.0)
        return total_budget * pct

    def to_dict(self) -> dict:
        return {
            "profile": self.profile.value,
            "allocations": {cat.name: pct for cat, pct in self.allocations.items()},
            "description": self.description,
        }


PRESETS: dict[BudgetProfile, BudgetAllocation] = {
    BudgetProfile.GAMING: BudgetAllocation(
        profile=BudgetProfile.GAMING,
        allocations={
            ComponentCategory.GPU: 0.35,
            ComponentCategory.CPU: 0.20,
            ComponentCategory.MOTHERBOARD: 0.10,
            ComponentCategory.RAM: 0.10,
            ComponentCategory.SSD: 0.07,
            ComponentCategory.PSU: 0.08,
            ComponentCategory.CASE: 0.05,
            ComponentCategory.COOLER: 0.05,
        },
        description="GPU-heavy gaming builds",
    ),
    BudgetProfile.PRODUCTIVITY: BudgetAllocation(
        profile=BudgetProfile.PRODUCTIVITY,
        allocations={
            ComponentCategory.GPU: 0.20,
            ComponentCategory.CPU: 0.30,
            ComponentCategory.MOTHERBOARD: 0.10,
            ComponentCategory.RAM: 0.15,
            ComponentCategory.SSD: 0.10,
            ComponentCategory.PSU: 0.07,
            ComponentCategory.CASE: 0.05,
            ComponentCategory.COOLER: 0.03,
        },
        description="CPU + RAM heavy for content creation",
    ),
    BudgetProfile.STREAMING: BudgetAllocation(
        profile=BudgetProfile.STREAMING,
        allocations={
            ComponentCategory.GPU: 0.30,
            ComponentCategory.CPU: 0.25,
            ComponentCategory.MOTHERBOARD: 0.10,
            ComponentCategory.RAM: 0.12,
            ComponentCategory.SSD: 0.08,
            ComponentCategory.PSU: 0.08,
            ComponentCategory.CASE: 0.04,
            ComponentCategory.COOLER: 0.03,
        },
        description="Balanced GPU+CPU for gaming and streaming",
    ),
    BudgetProfile.BALANCED: BudgetAllocation(
        profile=BudgetProfile.BALANCED,
        allocations={
            ComponentCategory.GPU: 0.25,
            ComponentCategory.CPU: 0.25,
            ComponentCategory.MOTHERBOARD: 0.10,
            ComponentCategory.RAM: 0.12,
            ComponentCategory.SSD: 0.08,
            ComponentCategory.PSU: 0.08,
            ComponentCategory.CASE: 0.06,
            ComponentCategory.COOLER: 0.06,
        },
        description="Evenly balanced for general use",
    ),
    BudgetProfile.BUDGET: BudgetAllocation(
        profile=BudgetProfile.BUDGET,
        allocations={
            ComponentCategory.GPU: 0.30,
            ComponentCategory.CPU: 0.22,
            ComponentCategory.MOTHERBOARD: 0.12,
            ComponentCategory.RAM: 0.12,
            ComponentCategory.SSD: 0.08,
            ComponentCategory.PSU: 0.07,
            ComponentCategory.CASE: 0.05,
            ComponentCategory.COOLER: 0.04,
        },
        description="Budget-focused, cheapest options first",
    ),
}


def get_preset(profile: BudgetProfile) -> BudgetAllocation:
    return PRESETS[profile]


def list_profiles() -> list[BudgetProfile]:
    return list(PRESETS.keys())
