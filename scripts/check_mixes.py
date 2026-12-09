"""
Check the page-based job mixes in data/mixes/ against their packets.

    python3 scripts/check_mixes.py            # all packets
    python3 scripts/check_mixes.py laws       # one packet
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
names = sys.argv[1:] or sorted(f.stem for f in (ROOT / "work" / "packets").glob("*.json"))
bad = 0
for name in names:
    packet = json.load(open(ROOT / "work" / "packets" / f"{name}.json", encoding="utf-8"))
    path = ROOT / "data" / "mixes" / f"{name}.json"
    if not path.exists():
        print(f"{name}: MISSING data/mixes/{name}.json")
        bad += 1
        continue
    out = json.load(open(path, encoding="utf-8"))["programmes"]
    occ = packet["occupations"]
    errors = []
    for p in packet["programmes"]:
        e = out.get(p["id"])
        if not e:
            errors.append(f"{p['id']}: no entry")
            continue
        mix = e.get("mix") or {}
        unknown = [k for k in mix if k not in occ]
        if unknown:
            errors.append(f"{p['id']}: unknown occupations {unknown}")
        if not 5 <= len(mix) <= 12:
            errors.append(f"{p['id']}: {len(mix)} jobs (need 5 to 12)")
        if abs(sum(mix.values()) - 1) > 0.011:
            errors.append(f"{p['id']}: shares sum to {sum(mix.values()):.3f}")
        if any(w < 0.02 for w in mix.values()):
            errors.append(f"{p['id']}: a share is under 0.02")
        if not isinstance(e.get("changed"), bool) or not e.get("note"):
            errors.append(f"{p['id']}: needs 'changed' (true/false) and a 'note'")
    extra = set(out) - {p["id"] for p in packet["programmes"]}
    if extra:
        errors.append(f"ids not in packet: {sorted(extra)}")
    changed = sum(bool(e.get("changed")) for e in out.values())
    print(f"{name}: {len(out)}/{len(packet['programmes'])} programmes, {changed} changed, {len(errors)} errors")
    for e in errors:
        print("   " + e)
    bad += len(errors)
sys.exit(1 if bad else 0)
