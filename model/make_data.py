"""Build training and validation messages. Usage: python3 model/make_data.py

Patterns are split before any filling in, so validation never shares a pattern
with training. Anything too close to the locked test set is thrown away.
"""
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from model.phrases import CLOSERS, OPENERS, PHRASES, SLOTS, SPELLINGS

TRAIN_PER_CLASS, VALID_PER_CLASS, TOO_CLOSE = 600, 60, 0.6


def fill(pattern, rng):
    def one(m):
        key = m.group(1)
        if key in ("qty", "qty2"):
            return rng.choice(["1", "2", "3", "4", "5", "ek", "do", "teen", "one", "two"])
        if key == "order":
            return rng.choice(["", "", "#", "no "]) + str(rng.randint(1000, 1999))
        if key == "amount":
            return rng.choice([str(rng.randrange(900, 9900, 50)), f"{rng.randrange(1, 9)},{rng.randrange(100, 999, 50)}"])
        if key == "tid":
            return str(rng.randrange(10**9, 10**11))
        if key == "phone":
            return f"0300 0000{rng.randrange(300, 999)}"
        if key == "n":
            return str(rng.randint(2, 12))
        return rng.choice(SLOTS[key.rstrip("2")])
    return re.sub(r"\{(\w+)\}", one, pattern)


def roughen(text, rng):
    """Add the kind of spelling and typing people really use."""
    words = [rng.choice(SPELLINGS[w]) if w in SPELLINGS and rng.random() < 0.35 else w for w in text.split(" ")]
    text = " ".join(words)
    if len(text) > 8 and rng.random() < 0.25:  # one slip of the finger
        i = rng.randrange(1, len(text) - 1)
        text = text[:i] + (text[i + 1] + text[i] + text[i + 2:] if rng.random() < 0.5 else text[i + 1:])
    r = rng.random()
    return text.capitalize() if r < 0.35 else text.upper() if r < 0.4 else text


def grams(text):
    t = f"  {text.lower()} "
    return {t[i:i + 3] for i in range(len(t) - 2)}


def overlap(a, b):
    return len(a & b) / len(a | b)


def build(patterns, count, rng, avoid):
    rows, seen, dropped = [], set(), 0
    for label, lines in patterns.items():
        made = tries = 0
        while made < count and tries < count * 40:
            tries += 1
            text = roughen(rng.choice(OPENERS) + fill(rng.choice(lines), rng) + rng.choice(CLOSERS), rng).strip()
            if text in seen:
                continue
            seen.add(text)
            g = grams(text)
            if any(overlap(g, other) >= TOO_CLOSE for other in avoid):
                dropped += 1
                continue
            rows.append({"text": text, "label": label})
            made += 1
    rng.shuffle(rows)
    return rows, dropped


def datasets(seed=7):
    rng = random.Random(seed)
    train, valid = {}, {}
    for label, lines in PHRASES.items():
        lines = lines[:]
        rng.shuffle(lines)
        cut = len(lines) // 6
        valid[label], train[label] = lines[:cut], lines[cut:]
    locked = [grams(r["text"]) for r in json.loads((ROOT / "data" / "locked_test.json").read_text(encoding="utf-8"))]
    a, da = build(train, TRAIN_PER_CLASS, rng, locked)
    b, db = build(valid, VALID_PER_CLASS, rng, locked)
    return a, b, da + db


if __name__ == "__main__":
    train, valid, dropped = datasets()
    out = ROOT / "model" / "data"
    out.mkdir(exist_ok=True)
    for name, rows in (("train", train), ("valid", valid)):
        (out / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{len(train)} training, {len(valid)} validation, {dropped} dropped for being too close to the test set")
