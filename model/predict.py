"""Load the trained model from model/trained and use it for one message at a time."""
import json
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent / "trained"


def load_classifier(folder=FOLDER):
    if not (Path(folder) / "triage.json").exists():
        sys.exit("No trained model found. Run python3 model/train.py first.")
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    settings = json.loads((Path(folder) / "triage.json").read_text(encoding="utf-8"))
    tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(folder, local_files_only=True).float().eval()

    def classify(text):
        with torch.no_grad():
            batch = tokenizer(text, truncation=True, max_length=settings["max_length"], return_tensors="pt")
            probs = model(**batch).logits.softmax(1)[0]
        best = int(probs.argmax())
        return settings["labels"][best], round(float(probs[best]), 2), settings["cutoff"]

    return classify
