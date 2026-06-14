"""FastAPI app: team + date-scoped queries feeding the Next.js scouting frontend.

Every endpoint returns only the subset for the current view. Run locally:

    uv run uvicorn serve.app:app --port 8800 --reload

The frontend reaches this via a same-origin Next.js rewrite (/api/* -> here), so CORS is not
required in dev; a permissive CORS layer is included for when the API is deployed cross-origin.
"""

from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from serve import data
from serve.metrics import TREND_METRICS, region_breakdown, trend_series

app = FastAPI(title="LCK Tactics API", version="1.0")

# Permissive CORS for cross-origin deploys; harmless behind the same-origin dev proxy.
_origins = os.environ.get("LCK_CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/teams")
def teams() -> list[dict[str, object]]:
    """All scoutable organizations with game counts and date spans."""
    return data.list_teams()


@app.get("/games")
def games(
    team: str | None = None,
    start: str | None = None,
    end: str | None = None,
) -> list[dict[str, object]]:
    """GameMeta list filtered by org participation + inclusive ISO date range."""
    return data.games_for(team, start, end).to_dict(orient="records")


@app.get("/games/{game_id}")
def game_detail(game_id: str) -> dict[str, object]:
    """One game's metadata plus its draft, in pick order."""
    f = data.get_frames()
    meta = f.games[f.games["game_id"] == game_id]
    if meta.empty:
        raise HTTPException(status_code=404, detail=f"game '{game_id}' not found")
    draft = f.drafts[f.drafts["game_id"] == game_id].sort_values("pick_order")
    return {
        "meta": meta.iloc[0].to_dict(),
        "draft": draft.to_dict(orient="records"),
    }


@app.get("/games/{game_id}/events")
def game_events(game_id: str) -> dict[str, object]:
    """All position events for one game (for the single-game scrubber), bucketed-ready."""
    f = data.get_frames()
    meta = f.games[f.games["game_id"] == game_id]
    if meta.empty:
        raise HTTPException(status_code=404, detail=f"game '{game_id}' not found")

    p = f.positions[f.positions["game_id"] == game_id].sort_values(["timestamp", "side", "role"])
    roster = (
        p[["champion", "team", "side", "role"]].drop_duplicates().to_dict(orient="records")
    )
    events = [
        {
            "t": float(r.timestamp),
            "champion": r.champion,
            "team": r.team,
            "side": r.side,
            "role": r.role,
            "x": round(float(r.x), 5),
            "y": round(float(r.y), 5),
            "confidence": round(float(r.confidence), 4),
        }
        for r in p.itertuples(index=False)
    ]
    return {
        "gameId": game_id,
        "durationSec": float(meta.iloc[0]["duration"]),
        "champions": roster,
        "events": events,
    }


@app.get("/positions")
def positions(
    team: str = Query(..., description="Organization to scout (required)."),
    start: str | None = None,
    end: str | None = None,
    role: str | None = None,
    champion: str | None = None,
    side: str | None = None,
    t_start: float | None = None,
    t_end: float | None = None,
) -> dict[str, object]:
    """Filtered position points aggregated across the selected games (heatmap + traces).

    Returns only x, y, t, and gameId -- enough for client-side KDE and per-game trace grouping.
    """
    df = data.positions_for(team, start, end, role, champion, side, t_start, t_end)
    return {
        "team": team,
        "count": int(len(df)),
        "games": int(df["game_id"].nunique()) if not df.empty else 0,
        "points": [
            {"x": round(float(x), 5), "y": round(float(y), 5), "t": float(t),
             "gameId": g, "champion": ch}
            for x, y, t, g, ch in zip(
                df["x"].to_numpy(), df["y"].to_numpy(), df["timestamp"].to_numpy(),
                df["game_id"].to_numpy(), df["champion"].to_numpy(), strict=True,
            )
        ],
    }


@app.get("/regions")
def regions(
    team: str = Query(..., description="Organization to scout (required)."),
    start: str | None = None,
    end: str | None = None,
    role: str | None = None,
    champion: str | None = None,
    side: str | None = None,
    t_start: float | None = None,
    t_end: float | None = None,
) -> dict[str, object]:
    """Time-in-region breakdown over the filtered subset (charts panel)."""
    df = data.positions_for(team, start, end, role, champion, side, t_start, t_end)
    return {
        "team": team,
        "sampleSize": int(len(df)),
        "regions": region_breakdown(df),
    }


@app.get("/trend")
def trend(
    team: str = Query(..., description="Organization to scout (required)."),
    metric: str = "jungle_topside_early",
    group_by: str = Query("week", pattern="^(week|patch)$"),
    start: str | None = None,
    end: str | None = None,
    role: str | None = "jungle",
) -> dict[str, object]:
    """Per-window value of a tendency metric across the date range (trend chart)."""
    if metric not in TREND_METRICS:
        raise HTTPException(status_code=400, detail=f"unknown metric '{metric}'")
    f = data.get_frames()
    df = data.positions_for(team, start, end, role=role)
    series = trend_series(df, metric, group_by, f.game_date, f.game_patch)
    return {
        "team": team,
        "metric": metric,
        "groupBy": group_by,
        "role": role,
        "points": series,
    }
