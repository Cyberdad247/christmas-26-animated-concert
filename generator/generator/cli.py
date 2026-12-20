"""CLI: python3 -m generator.cli {build-tree|packet <n|all>|gates|status}
Run from ~/workspace/christmas-26/generator/ . Offline, stdlib only."""
import json, sys
from .catalog import GEN_ROOT, SONGS
from .tree import build_manifest
from .packet import build_packet
from .gates import run_gates
from .router import seat_status

def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print(__doc__); return 2
    cmd = argv[0]
    if cmd == "build-tree":
        m = build_manifest()
        print(f"manifest.json: {m['totals']['songs']} songs, "
              f"music {m['totals']['music']}, skits {m['totals']['skits']} "
              f"({m['totals']['skit_seconds']}s)")
    elif cmd == "packet":
        which = argv[1] if len(argv) > 1 else "all"
        nums = [s[0] for s in SONGS] if which == "all" else [int(which)]
        for n in nums:
            p = build_packet(n)
            print(f"packet {n:02d} {p['title']} ({p['duration']}) "
                  f"marks={len(p['lip_sync_marks'])}")
    elif cmd == "gates":
        report = run_gates()
        (GEN_ROOT / "gate-report.json").write_text(json.dumps(report, indent=2))
        for c in report["checks"]:
            print(f"{'PASS' if c['pass'] else 'FAIL'}  {c['check']}  {c['detail']}")
        print(f"gates: {report['passed']}/{report['total']}")
        return 0 if report["all_pass"] else 1
    elif cmd == "status":
        for s in seat_status():
            print(f"{s['name']}: {s['status']}")
        print("Local fallbacks active; no network calls made.")
    else:
        print(f"unknown command {cmd!r}\n{__doc__}"); return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
