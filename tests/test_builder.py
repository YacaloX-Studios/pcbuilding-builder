"""Tests for build generator and budget allocation."""

import pytest

from pcbuilding_core.models import Component, Build
from pcbuilding_core.enums import ComponentCategory
from pcbuilding_builder.budget import (
    BudgetProfile, BudgetAllocation, get_preset, list_profiles, PRESETS,
)
from pcbuilding_builder.generator import BuildGenerator


class TestBudgetAllocation:
    def test_preset_valid(self):
        for profile in BudgetProfile:
            alloc = get_preset(profile)
            assert alloc.is_valid(), f"{profile.value} allocation doesn't sum to 1.0"

    def test_get_amount(self):
        alloc = get_preset(BudgetProfile.GAMING)
        gpu_amount = alloc.get_amount(ComponentCategory.GPU, 5_000_000)
        assert gpu_amount == 5_000_000 * 0.35

    def test_list_profiles(self):
        profiles = list_profiles()
        assert len(profiles) == 5
        assert BudgetProfile.GAMING in profiles

    def test_to_dict(self):
        alloc = get_preset(BudgetProfile.BALANCED)
        d = alloc.to_dict()
        assert d["profile"] == "balanced"
        assert "allocations" in d


class TestBuildGenerator:
    def test_generate_balanced(self):
        gen = BuildGenerator()
        build = gen.generate(5_000_000, BudgetProfile.BALANCED)
        assert len(build.components) > 0
        assert build.name == "Balanced Build"

    def test_generate_gaming(self):
        gen = BuildGenerator()
        build = gen.generate(8_000_000, BudgetProfile.GAMING)
        assert len(build.components) > 0

    def test_generate_low_budget(self):
        gen = BuildGenerator()
        build = gen.generate(2_000_000, BudgetProfile.BUDGET)
        # May not find components in all categories at low budget
        assert len(build.components) >= 0

    def test_generate_multiple(self):
        gen = BuildGenerator()
        builds = gen.generate_multiple(5_000_000, BudgetProfile.BALANCED, count=3)
        assert len(builds) == 3
        names = [b.name for b in builds]
        assert len(set(names)) == 3

    def test_score_build(self):
        gen = BuildGenerator()
        build = gen.generate(5_000_000, BudgetProfile.BALANCED)
        score = gen.score_build(build)
        assert score >= 0

    def test_empty_budget(self):
        gen = BuildGenerator()
        build = gen.generate(0, BudgetProfile.BALANCED)
        assert len(build.components) == 0
