"""Tests for map-region classification."""

from __future__ import annotations

from analyze.regions import REGIONS, classify, region_breakdown


def test_classify_returns_known_region():
    for x in (0.1, 0.3, 0.5, 0.7, 0.9):
        for y in (0.1, 0.3, 0.5, 0.7, 0.9):
            assert classify(x, y) in REGIONS


def test_bases_classified():
    assert classify(0.06, 0.06) == "base_blue"
    assert classify(0.94, 0.94) == "base_red"


def test_jungle_quadrant_split():
    # Blue top-side jungle: near blue base half (x+y<1) and top-side (y>x).
    assert classify(0.18, 0.55) == "jng_blue_top"
    # Red bot-side jungle: red half (x+y>1) and bot-side (x>y).
    assert classify(0.82, 0.45) == "jng_red_bot"


def test_mid_lane_on_main_diagonal():
    assert classify(0.5, 0.5) == "mid_lane"


def test_breakdown_sums_to_one():
    pts = [(0.1, 0.1), (0.5, 0.5), (0.18, 0.55), (0.82, 0.45), (0.5, 0.5)]
    bd = region_breakdown(pts)
    assert set(bd) == set(REGIONS)
    assert abs(sum(bd.values()) - 1.0) < 1e-9


def test_breakdown_empty_is_all_zero():
    bd = region_breakdown([])
    assert set(bd) == set(REGIONS)
    assert sum(bd.values()) == 0.0
