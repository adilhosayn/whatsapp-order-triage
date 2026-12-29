"""Fine tune a small multilingual model on made up messages.

Usage: python3 model/train.py            fine tune XLM RoBERTa (needs a GPU)
       python3 model/train.py baseline   simple character model on the CPU

The cutoff and the seed are chosen on the validation messages and the 44 older
samples. The locked test set is scored at the end and never used for a choice.
"""
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from model.make_data import datasets
from model.score import line, measure, pick_cutoff, read
from triage.rules import CATEGORIES

LABELS = list(CATEGORIES)
BASE = "FacebookAI/xlm-roberta-base"  # its training text included Urdu written in Roman letters
SEEDS, EPOCHS, BATCH, RATE, MAX_LENGTH = [1, 2, 3], 4, 32, 2e-5, 96


def dev_rows(valid):
    return [{"text": r["text"], "expect": r["label"]} for r in valid] + read("samples") + read("holdout")


def baseline(train, dev, test):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline

    clf = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2),
                        LogisticRegression(C=10, max_iter=2000))
    clf.fit([r["text"] for r in train], [LABELS.index(r["label"]) for r in train])
    p_dev, p_test = (clf.predict_proba([r["text"] for r in rows]) for rows in (dev, test))
    cutoff = pick_cutoff(dev, p_dev, LABELS)
    return {"cutoff": cutoff, "dev": measure(dev, p_dev, LABELS, cutoff), "test": measure(test, p_test, LABELS, cutoff)}


def fine_tune(train, dev, test, seed):
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

    random.seed(seed)
    torch.manual_seed(seed)
    device = "cuda" if torch.cuda.is_available() else sys.exit("No GPU found.")
    tok = AutoTokenizer.from_pretrained(BASE)
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE, num_labels=len(LABELS), id2label=dict(enumerate(LABELS)),
        label2id={c: i for i, c in enumerate(LABELS)}).to(device)
    steps = EPOCHS * -(-len(train) // BATCH)
    opt = torch.optim.AdamW(model.parameters(), lr=RATE, weight_decay=0.01)
    plan = get_linear_schedule_with_warmup(opt, steps // 10, steps)
    scaler = torch.amp.GradScaler("cuda")
    encode = lambda rows: tok([r["text"] for r in rows], truncation=True, padding=True, max_length=MAX_LENGTH, return_tensors="pt").to(device)

    def predict(rows):
        model.eval()
        out = []
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):
            for i in range(0, len(rows), 64):
                out += model(**encode(rows[i:i + 64])).logits.float().softmax(1).cpu().tolist()
        return out

    started, rows = time.time(), train[:]
    for epoch in range(EPOCHS):
        model.train()
        random.shuffle(rows)
        total = 0.0
        for i in range(0, len(rows), BATCH):
            part = rows[i:i + BATCH]
            target = torch.tensor([LABELS.index(r["label"]) for r in part], device=device)
            with torch.autocast("cuda", dtype=torch.float16):
                loss = torch.nn.functional.cross_entropy(model(**encode(part)).logits.float(), target, label_smoothing=0.05)
            opt.zero_grad()
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(opt)
            scaler.update()
            plan.step()
            total += loss.item() * len(part)
        print(f"seed {seed} epoch {epoch + 1} loss {total / len(rows):.3f} after {time.time() - started:.0f}s", flush=True)
    p_dev = predict(dev)
    cutoff = pick_cutoff(dev, p_dev, LABELS)
    result = {"seed": seed, "cutoff": cutoff, "seconds": round(time.time() - started),
              "gpu": torch.cuda.get_device_name(0), "peak_gb": round(torch.cuda.max_memory_allocated() / 1e9, 1),
              "base": BASE, "base_revision": getattr(model.config, "_commit_hash", None),
              "dev": measure(dev, p_dev, LABELS, cutoff), "test": measure(test, predict(test), LABELS, cutoff)}
    return result, model, tok


def main():
    train, valid, _ = datasets()
    dev, test = dev_rows(valid), read("locked_test")
    out = ROOT / "model"
    if "baseline" in sys.argv[1:]:
        result = baseline(train, dev, test)
        (out / "baseline_results.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
        print(line("rules, dev", measure(dev)), line("baseline, dev", result["dev"]), sep="\n")
        print(line("rules, test", measure(test)), line("baseline, test", result["test"]), sep="\n")
        return
    results, best = [], None
    for seed in SEEDS:
        result, model, tok = fine_tune(train, dev, test, seed)
        results.append(result)
        print(line(f"seed {seed}, dev", result["dev"]), line(f"seed {seed}, test", result["test"]), sep="\n", flush=True)
        cost = 2 * result["dev"]["wrong_pile"] + result["dev"]["extra_human"]
        if best is None or cost < best:  # chosen on dev, not on the test
            best = cost
            folder = out / "trained"
            model.half().save_pretrained(folder)
            tok.save_pretrained(folder)
            (folder / "triage.json").write_text(json.dumps(
                {"labels": LABELS, "cutoff": result["cutoff"], "max_length": MAX_LENGTH, "seed": seed}), encoding="utf-8")
            kept = seed
        del model
    (out / "gpu_results.json").write_text(json.dumps({"kept_seed": kept, "runs": results}, indent=1, ensure_ascii=False), encoding="utf-8")
    print("kept seed", kept)


if __name__ == "__main__":
    main()
