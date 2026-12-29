import json
import unittest
from pathlib import Path

from model.make_data import PHRASES, TOO_CLOSE, datasets, grams, overlap
from model.score import measure, pick_cutoff
from triage import triage

DATA = Path(__file__).parent.parent / "data"


def always(category, score=0.9, cutoff=0.5):
    return lambda text: (category, score, cutoff)


class WithAModel(unittest.TestCase):
    def test_the_model_decides_a_plain_message(self):
        r = triage("kapra patla hai", classifier=always("complaint"))
        self.assertEqual((r["category"], r["by_model"], r["priority"]), ("complaint", True, "high"))

    def test_a_weak_score_goes_to_a_person(self):
        r = triage("kapra patla hai", classifier=always("complaint", 0.4))
        self.assertEqual((r["category"], r["best_guess"]), ("needs_human", "Complaint"))

    def test_the_model_cannot_override_the_safety_checks(self):
        for text in ("I will go to consumer court", "[voice note 0:42]", "مجھے دو سوٹ چاہییں", "60 suits chahiye", "don't cancel my order 1039"):
            self.assertEqual(triage(text, classifier=always("new_order", 0.99))["category"], "needs_human", text)

    def test_a_complaint_the_model_doubts_still_comes_early(self):
        r = triage("ye fraud hai kya?? paise wapis karo jaldi", classifier=always("complaint", 0.4))
        self.assertEqual((r["category"], r["priority"]), ("needs_human", "urgent"))

    def test_a_person_still_has_the_last_word(self):
        r = triage("ok", category="payment", classifier=always("new_order"))
        self.assertEqual((r["category"], r["by_model"]), ("payment", False))


class TrainingData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train, cls.valid, _ = datasets()
        cls.locked = json.loads((DATA / "locked_test.json").read_text(encoding="utf-8"))

    def test_same_every_time_and_balanced(self):
        self.assertEqual(datasets()[0][:50], self.train[:50])
        for label in PHRASES:
            self.assertEqual(sum(r["label"] == label for r in self.train), 600)

    def test_nothing_in_training_is_close_to_the_locked_test(self):
        locked = [grams(r["text"]) for r in self.locked]
        for row in self.train + self.valid:
            g = grams(row["text"])
            self.assertLess(max(overlap(g, x) for x in locked), TOO_CLOSE, row["text"])

    def test_no_message_has_two_labels(self):
        seen = {}
        for row in self.train:
            self.assertEqual(seen.setdefault(row["text"].lower(), row["label"]), row["label"], row["text"])


class Scoring(unittest.TestCase):
    def test_counts_and_cutoff(self):
        rows = [{"text": "a", "expect": "payment"}, {"text": "b", "expect": "payment"}, {"text": "c", "expect": "needs_human"}]
        probs, labels = [[0.95, 0.05], [0.4, 0.6], [0.55, 0.45]], ["payment", "delivery"]
        m = measure(rows, probs, labels, 0.5)
        self.assertEqual((m["right"], m["wrong_pile"], m["extra_human"]), (1, 2, 0))
        self.assertEqual(pick_cutoff(rows, probs, labels), 0.7)
