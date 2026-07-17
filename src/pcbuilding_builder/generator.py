"""Build generator — pipeline that selects compatible components within budget."""

from __future__ import annotations

from typing import Optional

from pcbuilding_core.enums.categories import ComponentCategory
from pcbuilding_core.enums.currency import Currency
from pcbuilding_core.models.build import Build
from pcbuilding_core.models.component import Component
from pcbuilding_compatibility.engine import CompatibilityEngine
from pcbuilding_database.catalog import CatalogManager
from pcbuilding_benchmark.estimator import BenchmarkEstimator
from pcbuilding_builder.budget import BudgetAllocation, BudgetProfile, get_preset


class BuildGenerator:
    """Generates optimal PC builds via a pipeline architecture."""

    def __init__(
        self,
        catalog: CatalogManager | None = None,
        engine: CompatibilityEngine | None = None,
        estimator: BenchmarkEstimator | None = None,
    ):
        self._catalog = catalog or CatalogManager()
        self._engine = engine or CompatibilityEngine()
        self._estimator = estimator or BenchmarkEstimator()

    def generate(
        self,
        budget_cop: float,
        profile: BudgetProfile = BudgetProfile.BALANCED,
        priority: str = "overall",
    ) -> Build:
        """Generate a build within budget using the given profile."""
        allocation = get_preset(profile)
        components: list[Component] = []

        pipeline_order = [
            ComponentCategory.CPU,
            ComponentCategory.GPU,
            ComponentCategory.MOTHERBOARD,
            ComponentCategory.RAM,
            ComponentCategory.SSD,
            ComponentCategory.PSU,
            ComponentCategory.CASE,
            ComponentCategory.COOLER,
        ]

        for category in pipeline_order:
            budget_for_cat = allocation.get_amount(category, budget_cop)
            candidates = self._find_candidates(category, budget_for_cat, components)
            if candidates:
                best = candidates[0]
                price = best.price_cop or best.price_usd
                components.append(self._entry_to_component(best, price))

        build = Build(name=f"{profile.value.title()} Build", components=components)

        result = self._engine.check(build)
        if not result.is_compatible:
            build = self._filter_incompatible(build, result)

        return build

    def generate_multiple(
        self,
        budget_cop: float,
        profile: BudgetProfile = BudgetProfile.BALANCED,
        count: int = 3,
    ) -> list[Build]:
        """Generate multiple build options."""
        builds = []
        for i in range(count):
            b = self.generate(budget_cop, profile)
            b.name = f"{profile.value.title()} Build #{i + 1}"
            builds.append(b)
        return builds

    def optimize(self, build: Build, budget_cop: float, profile: BudgetProfile) -> Build:
        """Upgrade components within remaining budget."""
        total_spent = sum(c.price or 0 for c in build.components if c.price)
        remaining = budget_cop - total_spent
        if remaining <= 0:
            return build

        allocation = get_preset(profile)
        optimized = list(build.components)

        for category in ComponentCategory:
            current = next((c for c in optimized if c.category == category), None)
            if not current:
                continue

            budget_for_cat = allocation.get_amount(category, budget_cop)
            candidates = self._find_candidates(category, budget_for_cat, optimized, exclude=current.name)

            for candidate in candidates:
                candidate_price = candidate.price_cop or candidate.price_usd or 0
                current_price = current.price or 0
                price_diff = candidate_price - current_price
                if 0 < price_diff <= remaining:
                    idx = optimized.index(current)
                    optimized[idx] = self._entry_to_component(candidate, candidate_price)
                    remaining -= price_diff
                    break

        return Build(name=build.name, components=optimized)

    def score_build(self, build: Build) -> float:
        """Score a build based on benchmark + compatibility."""
        bench = self._estimator.estimate_build(build)
        result = self._engine.check(build)
        error_count = sum(1 for i in result.issues if i.severity.value == 1)
        penalty = error_count * 500
        return max(0, bench.overall_score - penalty)

    def _find_candidates(
        self,
        category: ComponentCategory,
        max_price_cop: float,
        existing: list[Component],
        exclude: str = "",
    ) -> list:
        """Find compatible candidates within budget."""
        candidates = self._catalog.get_all(category)
        compatible = []

        for entry in candidates:
            if entry.name == exclude:
                continue
            price = entry.price_cop or entry.price_usd or 0
            if price > max_price_cop and price > 0:
                continue

            comp = self._entry_to_component(entry, price)
            test_components = existing + [comp]
            test_build = Build(name="test", components=test_components)
            result = self._engine.check(test_build)
            if result.is_compatible:
                compatible.append(entry)

        compatible.sort(key=lambda e: e.price_cop or e.price_usd or 0, reverse=True)
        return compatible

    def _entry_to_component(self, entry, price: float | None) -> Component:
        return Component(
            name=entry.name,
            category=entry.category,
            brand=entry.brand,
            specs=dict(entry.specs),
            price=price,
            currency=Currency.COP,
        )

    def _filter_incompatible(self, build: Build, result) -> Build:
        """Remove components that cause errors."""
        problem_names = set()
        for issue in result.issues:
            if issue.severity.value == 1:  # ERROR
                if hasattr(issue, "component_a"):
                    problem_names.add(issue.component_a)
                if hasattr(issue, "component_b"):
                    problem_names.add(issue.component_b)

        filtered = [c for c in build.components if c.name not in problem_names]
        return Build(name=build.name, components=filtered)
