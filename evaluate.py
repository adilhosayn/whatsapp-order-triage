"""Print how often the rules agree with the labels in the two sample files."""
import json
from pathlib import Path

from triage import triage

for name in ("samples", "holdout"):
    rows = json.loads((Path(__file__).parent / "data" / f"{name}.json").read_text(encoding="utf-8"))
    results = [(r, triage(r["text"], r["sender"])["category"]) for r in rows]
    misses = [(r, got) for r, got in results if got != r["expect"]]
    print(f"{name}: {len(rows) - len(misses)} of {len(rows)} match the label")
    for r, got in misses:
        print(f"   expected {r['expect']}, got {got}: {r['text'][:70]}")
