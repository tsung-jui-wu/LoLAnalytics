"""Server-side aggregates for the charts panel: time-in-region and temporal trends.

These return compact summaries (a handful of numbers), never raw points -- the heavy per-point
work (KDE) happens client-side on the filtered subset. The trend metric reflects the drift the
synthetic generator bakes into each team's jungle pathing.
"""

from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

from analyze.regions import REGIONS, classify

# Metrics the /trend endpoint can compute. Each maps to a per-bucket fraction in [0, 1].
TREND_METRICS: tuple[str, ...] = ("jungle_topside_early", "early_aggression")
EARLY_WINDOW_SEC = 180.0  # first 3 minutes -- the laning/clear phase


def region_breakdown(df: pd.DataFrame) -> dict[str, float]:
    """Fraction of the given position rows in each map region (all REGIONS keys present)."""
    if df.empty:
        return dict.fromkeys(REGIONS, 0.0)
    counts = dict.fromkeys(REGIONS, 0)
    for x, y in zip(df["x"].to_numpy(), df["y"].to_numpy(), strict=True):
        counts[classify(float(x), float(y))] += 1
    total = len(df)
    return {region: counts[region] / total for region in REGIONS}


def _week_label(iso_date: str) -> str:
    """Monday of the date's week, as an ISO string (sortable, readable bucket key)."""
    d = date.fromisoformat(iso_date)
    return (d - timedelta(days=d.weekday())).isoformat()


def _bucket_keys(
    df: pd.DataFrame, group_by: str, game_date: dict[str, str], game_patch: dict[str, str]
) -> pd.Series:
    if group_by == "patch":
        return df["game_id"].map(game_patch)
    return df["game_id"].map(lambda g: _week_label(game_date[g]))


def _metric_hit(df: pd.DataFrame, metric: str) -> pd.Series:
    """Boolean per-row indicator for a trend metric over the early window."""
    if metric == "jungle_topside_early":
        # Top-side of the map = y > x. Captures top-side jungle invades/clears.
        return df["y"] > df["x"]
    if metric == "early_aggression":
        # Proxy: presence in the enemy/contested half (away from one's own base diagonal).
        return (df["x"] + df["y"]) > 1.0
    raise ValueError(f"unknown metric: {metric}")


def trend_series(
    df: pd.DataFrame,
    metric: str,
    group_by: str,
    game_date: dict[str, str],
    game_patch: dict[str, str],
) -> list[dict[str, object]]:
    """Per-bucket value of `metric` over the early window, sorted by bucket.

    `df` should already be scoped to the team + date range + role. Returns points
    {bucket, value, samples, games} for a line chart.
    """
    early = df[df["timestamp"] < EARLY_WINDOW_SEC]
    if early.empty:
        return []

    buckets = _bucket_keys(early, group_by, game_date, game_patch)
    hits = _metric_hit(early, metric).astype(float)
    work = pd.DataFrame(
        {
            "bucket": buckets.to_numpy(),
            "hit": hits.to_numpy(),
            "game_id": early["game_id"].to_numpy(),
        }
    )

    out: list[dict[str, object]] = []
    for bucket, grp in work.groupby("bucket", sort=True):
        out.append(
            {
                "bucket": str(bucket),
                "value": float(grp["hit"].mean()),
                "samples": int(len(grp)),
                "games": int(grp["game_id"].nunique()),
            }
        )
    return out
