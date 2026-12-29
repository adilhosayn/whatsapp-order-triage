"""Score a classifier the same way for the rules, the simple baseline and the model."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from triage import triage

CUTOFFS = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]


def read(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


def measure(rows, probs=None, labels=None, cutoff=0.5):
    """probs is one row of category scores per message, or None for the rules."""
    right = wrong_pile = extra_human = 0
    misses = []
    for i, row in enumerate(rows):
        classifier = None
        if probs is not None:
            best = max(range(len(labels)), key=lambda j: probs[i][j])
            classifier = lambda _, b=best, p=float(probs[i][best]): (labels[b], p, cutoff)
        got = triage(row["text"], row.get("sender", ""), classifier=classifier)["category"]
        if got == row["expect"]:
            right += 1
            continue
        misses.append({"text": row["text"], "expect": row["expect"], "got": got})
        if got == "needs_human":
            extra_human += 1
        else:
            wrong_pile += 1
    return {"right": right, "wrong_pile": wrong_pile, "extra_human": extra_human, "total": len(rows), "misses": misses}


def pick_cutoff(rows, probs, labels):
    """A wrong pile costs twice as much as asking a person. Never uses the test set."""
    def cost(c):
        m = measure(rows, probs, labels, c)
        return 2 * m["wrong_pile"] + m["extra_human"]
    return min(CUTOFFS, key=lambda c: (cost(c), c))


def line(name, m):
    return f"{name}: {m['right']} of {m['total']} right, {m['wrong_pile']} in a wrong pile, {m['extra_human']} sent to a person without need"


if __name__ == "__main__":
    print(line("rules on the locked test", measure(read("locked_test"))))
