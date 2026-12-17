"""Model-seat router. Seats are NAMED interfaces, not live endpoints:
Codex Astra 6.4 (BLOCKED) and Gemini 4 Neon (UNVERIFIED) have no verified
route/credential, so every call resolves to a deterministic local fallback
and reports seat status. NO network calls are made here. Wiring a seat =
adding an adapter after the user provides a legitimate endpoint+credential
via secure vault and approves it (iron gate)."""
import re
from pathlib import Path
from .catalog import GEN_ROOT

def seat_status() -> list:
    text = (GEN_ROOT / "config" / "models.yaml").read_text()
    seats = []
    for m in re.finditer(r"^  (\w+):\n(?:.*\n)*?    name: \"([^\"]+)\"\n"
                         r"(?:.*\n)*?    status: \"([^\"]+)\"", text, re.M):
        seats.append({"seat": m.group(1), "name": m.group(2),
                      "status": m.group(3)})
    return seats

class LocalTemplateCompiler:
    """Fallback for the builder seat: deterministic packet text."""
    seat = "codex_astra_6_4"
    def compile_note(self, song: dict) -> str:
        return (f"Packet compiled locally (seat BLOCKED, fallback active). "
                f"Track {song['n']} '{song['title']}', Act {song['act']}, "
                f"{song['duration']}, composition={song['composition']}.")

class LocalGeometryQC:
    """Fallback for the multimodal seat: numeric QC instead of vision."""
    seat = "gemini_4_neon"
    def critique_anchor(self, spec: dict) -> dict:
        pts = spec["blocking"]
        xs = [p["x"] for p in pts]
        return {"performers": len(pts),
                "x_span": round(max(xs) - min(xs), 3) if xs else 0,
                "in_frame": all(0.05 <= p["x"] <= 0.95 for p in pts),
                "method": "local geometry QC (seat UNVERIFIED, no vision call)"}

def route(task: str):
    """task: 'compile' | 'vision_qc'. Always returns a working local impl
    plus the seat status it stands in for."""
    status = {s["seat"]: s["status"] for s in seat_status()}
    if task == "compile":
        return LocalTemplateCompiler(), status.get("codex_astra_6_4", "?")
    if task == "vision_qc":
        return LocalGeometryQC(), status.get("gemini_4_neon", "?")
    raise ValueError(f"unknown task {task!r}")
