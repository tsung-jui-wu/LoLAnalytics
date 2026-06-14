"""Champion archetype knowledge lookup.

A small, hand-seeded prior describing the *style* of each champion in the synthetic pool. The
synthetic generator reads these to make movement archetype-consistent (a high-`scaling` botlane
should farm early and group late; a high-`aggression` jungler should invade/gank earlier), and
the Phase 4B pre-game scouting report will reuse them as comp-level priors.

These are deliberately coarse, interpretable numbers -- not learned weights. See PROJECT_PLAN.md
"Modeling philosophy": priors beat sparsity, interpretability is a feature.

`scaling` and `aggression` are in [0, 1]. `side_pref` is which half of the map the champion's
kit wants to operate in during laning ("top"/"bot"/"neutral"). `tags` are free-form style labels
(dive, poke, splitpush, engage, scaling, pick, roam, tank, carry).

The pool is 10 champions per role (50 total) -- deep enough that a Bo5 Hard Fearless series
(up to 10 picks per role across both teams) never exhausts a role.
"""

from __future__ import annotations

from dataclasses import dataclass

from transform.models import ROLES


@dataclass(frozen=True)
class ChampionArchetype:
    """Coarse style prior for a single champion.

    Attributes:
        champion: Champion name (the lookup key).
        role: Primary role this champion is drafted into in the synthetic pool.
        scaling: Late-game scaling weight in [0, 1] (1 = wants to reach late game).
        aggression: Early-game aggression in [0, 1] (1 = wants early skirmishes/roams/invades).
        side_pref: Map half the kit prefers during laning ("top" | "bot" | "neutral").
        tags: Free-form style labels (dive/poke/splitpush/engage/scaling/pick/roam/tank/carry).
    """

    champion: str
    role: str
    scaling: float
    aggression: float
    side_pref: str
    tags: tuple[str, ...]


# 10 champions per role. Values are illustrative priors, not measured stats.
_ARCHETYPES: tuple[ChampionArchetype, ...] = (
    # --- top ---------------------------------------------------------------------------------
    ChampionArchetype("K'Sante", "top", 0.70, 0.45, "top", ("tank", "engage")),
    ChampionArchetype("Gnar", "top", 0.55, 0.50, "top", ("poke", "engage")),
    ChampionArchetype("Aatrox", "top", 0.45, 0.70, "top", ("dive", "carry")),
    ChampionArchetype("Jax", "top", 0.80, 0.40, "top", ("splitpush", "scaling")),
    ChampionArchetype("Renekton", "top", 0.30, 0.85, "top", ("dive", "engage")),
    ChampionArchetype("Gragas", "top", 0.55, 0.55, "neutral", ("engage", "pick")),
    ChampionArchetype("Rumble", "top", 0.65, 0.45, "top", ("poke", "engage")),
    ChampionArchetype("Ornn", "top", 0.85, 0.30, "top", ("tank", "scaling", "engage")),
    ChampionArchetype("Jayce", "top", 0.40, 0.75, "top", ("poke", "splitpush")),
    ChampionArchetype("Camille", "top", 0.55, 0.65, "top", ("splitpush", "dive")),
    # --- jungle ------------------------------------------------------------------------------
    ChampionArchetype("Vi", "jungle", 0.45, 0.75, "neutral", ("dive", "pick", "engage")),
    ChampionArchetype("Lee Sin", "jungle", 0.30, 0.90, "neutral", ("dive", "roam")),
    ChampionArchetype("Maokai", "jungle", 0.65, 0.45, "neutral", ("tank", "engage")),
    ChampionArchetype("Sejuani", "jungle", 0.70, 0.40, "neutral", ("tank", "engage")),
    ChampionArchetype("Nidalee", "jungle", 0.40, 0.80, "neutral", ("poke", "roam")),
    ChampionArchetype("Jarvan IV", "jungle", 0.50, 0.70, "neutral", ("dive", "engage")),
    ChampionArchetype("Viego", "jungle", 0.55, 0.65, "neutral", ("dive", "carry")),
    ChampionArchetype("Wukong", "jungle", 0.50, 0.60, "neutral", ("dive", "engage")),
    ChampionArchetype("Xin Zhao", "jungle", 0.40, 0.80, "neutral", ("dive", "engage")),
    ChampionArchetype("Kindred", "jungle", 0.85, 0.30, "neutral", ("scaling", "carry")),
    # --- mid ---------------------------------------------------------------------------------
    ChampionArchetype("Azir", "mid", 0.90, 0.30, "neutral", ("scaling", "carry")),
    ChampionArchetype("Ahri", "mid", 0.55, 0.65, "neutral", ("roam", "pick")),
    ChampionArchetype("Orianna", "mid", 0.80, 0.35, "neutral", ("scaling", "engage")),
    ChampionArchetype("Sylas", "mid", 0.50, 0.70, "neutral", ("roam", "dive")),
    ChampionArchetype("Syndra", "mid", 0.80, 0.40, "neutral", ("poke", "scaling", "carry")),
    ChampionArchetype("Taliyah", "mid", 0.55, 0.65, "neutral", ("roam", "poke")),
    ChampionArchetype("Hwei", "mid", 0.75, 0.40, "neutral", ("poke", "scaling")),
    ChampionArchetype("Corki", "mid", 0.80, 0.35, "neutral", ("scaling", "poke", "carry")),
    ChampionArchetype("Yone", "mid", 0.65, 0.55, "neutral", ("dive", "carry")),
    ChampionArchetype("LeBlanc", "mid", 0.40, 0.80, "neutral", ("roam", "pick")),
    # --- adc ---------------------------------------------------------------------------------
    ChampionArchetype("Aphelios", "adc", 0.90, 0.25, "bot", ("scaling", "carry")),
    ChampionArchetype("Varus", "adc", 0.65, 0.50, "bot", ("poke", "scaling")),
    ChampionArchetype("Jinx", "adc", 0.95, 0.20, "bot", ("scaling", "carry")),
    ChampionArchetype("Kai'Sa", "adc", 0.75, 0.45, "bot", ("scaling", "dive", "carry")),
    ChampionArchetype("Lucian", "adc", 0.35, 0.80, "bot", ("dive", "carry")),
    ChampionArchetype("Ezreal", "adc", 0.70, 0.40, "bot", ("poke", "scaling")),
    ChampionArchetype("Zeri", "adc", 0.85, 0.35, "bot", ("scaling", "carry")),
    ChampionArchetype("Xayah", "adc", 0.80, 0.35, "bot", ("scaling", "carry")),
    ChampionArchetype("Senna", "adc", 0.75, 0.40, "bot", ("poke", "scaling", "roam")),
    ChampionArchetype("Caitlyn", "adc", 0.70, 0.45, "bot", ("poke", "scaling")),
    # --- support -----------------------------------------------------------------------------
    ChampionArchetype("Rakan", "support", 0.40, 0.75, "bot", ("engage", "roam")),
    ChampionArchetype("Nautilus", "support", 0.45, 0.70, "bot", ("engage", "pick")),
    ChampionArchetype("Thresh", "support", 0.50, 0.65, "bot", ("pick", "roam")),
    ChampionArchetype("Lulu", "support", 0.80, 0.25, "bot", ("scaling", "carry")),
    ChampionArchetype("Leona", "support", 0.40, 0.80, "bot", ("engage", "dive")),
    ChampionArchetype("Renata Glasc", "support", 0.70, 0.35, "bot", ("scaling", "engage")),
    ChampionArchetype("Alistar", "support", 0.45, 0.70, "bot", ("engage", "roam")),
    ChampionArchetype("Karma", "support", 0.65, 0.45, "bot", ("poke", "scaling")),
    ChampionArchetype("Braum", "support", 0.55, 0.55, "bot", ("engage", "tank")),
    ChampionArchetype("Milio", "support", 0.75, 0.30, "bot", ("scaling", "poke")),
)

CHAMPION_ARCHETYPES: dict[str, ChampionArchetype] = {a.champion: a for a in _ARCHETYPES}

# Per-role champion lists, in declaration order, for comfort-pool construction in ingest/teams.py.
CHAMPIONS_BY_ROLE: dict[str, list[str]] = {
    role: [a.champion for a in _ARCHETYPES if a.role == role] for role in ROLES
}

# Neutral fallback so analysis never crashes on an unknown champion (e.g. a future CV detection).
_DEFAULT = ChampionArchetype("Unknown", "mid", 0.5, 0.5, "neutral", ())


def archetype(champion: str) -> ChampionArchetype:
    """Look up a champion's archetype, falling back to a neutral default if unseen."""
    return CHAMPION_ARCHETYPES.get(champion, _DEFAULT)
