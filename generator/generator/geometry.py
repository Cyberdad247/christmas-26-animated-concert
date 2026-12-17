"""Geometric reasoning organ: composition by math, not brute force.
Normalized frame coordinates (0..1, origin top-left). Golden ratio
phi = 1.618; thirds at 1/3, 2/3. Symmetry for choir/cathedral numbers,
asymmetry for Mr. G chaos / intimate beats (LIVING-GENERATOR.md)."""
import math

PHI = (1 + math.sqrt(5)) / 2
GOLD_A, GOLD_B = 1 / PHI**2, 1 / PHI          # 0.382, 0.618
THIRDS = (1 / 3, 2 / 3)

CAMERA_FAMILIES = {
    "proscenium_wide": {"lens_mm": 24, "height": "eye", "move": "slow push-in"},
    "hero_low": {"lens_mm": 35, "height": "low", "move": "tilt up on entrance"},
    "orbit": {"lens_mm": 50, "height": "eye", "move": "arc around subject pair"},
    "overhead_spiral": {"lens_mm": 28, "height": "overhead", "move": "descending spiral"},
    "intimate_close": {"lens_mm": 85, "height": "eye", "move": "static, shallow DOF"},
    "aerial_reveal": {"lens_mm": 21, "height": "aerial", "move": "pull-back reveal"},
}

def anchor_points(mode: str) -> dict:
    if mode == "symmetry":
        return {"primary": (0.5, GOLD_A), "secondary": [(GOLD_A, 0.5), (GOLD_B, 0.5)],
                "horizon_y": GOLD_B, "rule": "mirror about x=0.5; hero on center axis"}
    return {"primary": (GOLD_B, GOLD_A), "secondary": [(THIRDS[0], THIRDS[1])],
            "horizon_y": THIRDS[1],
            "rule": "hero on golden point (0.618,0.382); negative space opposite"}

def blocking(count: int, mode: str, depth_rows: int = 2) -> list:
    """Stage blocking coordinates for 1-12 performers, spacing by ratio."""
    count = max(1, min(12, count))
    pts = []
    if count == 1:
        return [{"x": 0.5 if mode == "symmetry" else GOLD_B, "y": 0.55, "row": 0}]
    front = math.ceil(count * (2 / 3)) if count > 4 else count
    rows = [(front, 0.62, 1.0), (count - front, 0.40, 0.78)] if count > 4 else [(count, 0.58, 1.0)]
    for row_i, (k, y, scale) in enumerate(rows):
        if k == 0:
            continue
        span = 0.72 * scale
        for i in range(k):
            t = 0.5 if k == 1 else i / (k - 1)
            x = 0.5 + (t - 0.5) * span
            if mode == "asymmetry":
                x = GOLD_B + (t - 0.5) * span * 0.9
                y_i = y + 0.03 * math.sin(i * PHI)   # computed stagger, not random
            else:
                y_i = y
            pts.append({"x": round(min(0.95, max(0.05, x)), 3),
                        "y": round(y_i, 3), "row": row_i})
    return pts

def anchor_specs(mode: str, cast_count: int) -> dict:
    """The 3 locked anchors per song: opening / chorus peak / closing."""
    pts = anchor_points(mode)
    return {
        "opening": {"composition": pts, "camera": "proscenium_wide",
                    "blocking": blocking(cast_count, mode),
                    "note": "cold open on signature image; song starts <3s"},
        "chorus_peak": {"composition": pts,
                        "camera": "orbit" if mode == "symmetry" else "hero_low",
                        "blocking": blocking(cast_count, mode),
                        "note": "title card lands here (standalone); dance hit ON downbeat"},
        "closing": {"composition": pts, "camera": "aerial_reveal",
                    "blocking": blocking(cast_count, "symmetry"),
                    "note": "resolve to symmetry; handoff to skit/next number"},
    }
