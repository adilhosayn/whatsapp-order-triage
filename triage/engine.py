"""Turn one message into one row for the queue."""
import re

from .extract import extract
from .reply import draft
from .rules import CATEGORIES, DONT_CANCEL, HUMAN, MEDIA, ROMAN_URDU, RULES, URDU_SCRIPT

HUMAN_BELOW = 0.5   # under this score the tool does not guess
BULK_QUANTITY = 20
# When two categories tie, the one that hurts most if missed comes first.
TIE_ORDER = ["complaint", "change_cancel", "payment", "delivery", "new_order", "product_question"]
PRIORITIES = ["urgent", "high", "normal", "low"]


def language_of(text):
    if URDU_SCRIPT.search(text):
        return "urdu_script"
    hits, words = len(ROMAN_URDU.findall(text)), len(text.split())
    return "roman_urdu" if hits >= 3 or (hits and hits / max(words, 1) >= 0.2) else "english"


def score(text, info):
    scores, why = {c: 0 for c in TIE_ORDER}, {c: [] for c in TIE_ORDER}
    keep = bool(DONT_CANCEL.search(text))
    searched = DONT_CANCEL.sub(" ", text)
    for category, weight, rx, reason in RULES:
        m = rx.search(searched)
        if m:
            scores[category] += weight
            why[category].append({"reason": reason, "match": m.group(0).strip()})
    if info["items"] and not info["order_number"]:
        scores["new_order"] += 1
        why["new_order"].append({"reason": "names a product from the catalogue", "match": ""})
        if any(i["quantity"] for i in info["items"]):
            scores["new_order"] += 1
            why["new_order"].append({"reason": "gives a quantity", "match": ""})
        if info["address"]:
            scores["new_order"] += 1
            why["new_order"].append({"reason": "gives an address", "match": ""})
    return scores, why, keep


def confidence_of(scores, category):
    top = scores[category]
    rival = max(v for c, v in scores.items() if c != category)
    strength = 0.3 + 0.13 * min(top, 5)
    return round(strength * (top / (top + 0.35 * rival)), 2) if top else 0.0


def missing_for(category, info, flags):
    need = []
    if category == "new_order":
        rows = info["items"]
        if not rows:
            need.append("item")
        if not rows or any(not r["quantity"] for r in rows):
            need.append("quantity")
        if any(r["needs_size"] and not r["size"] for r in rows):
            need.append("size")
        need += [f for f in ("name", "phone", "address", "city") if not info[f]]
    elif category == "payment" and flags["payment_claimed"]:
        need += [label for key, label in (("order_number", "order number"), ("amount", "amount"),
                                          ("payment_reference", "transaction reference")) if not info[key]]
    elif category == "delivery" and not flags["delivery_general"] and not info["order_number"]:
        need.append("order number")
    elif category == "change_cancel":
        if not info["order_number"]:
            need.append("order number")
        if flags["vague_change"]:
            need.append("what to change")
    elif category == "complaint":
        if not info["order_number"]:
            need.append("order number")
        if flags["vague_complaint"]:
            need.append("what went wrong")
    return need


def priority_of(category, info, flags, serious):
    if serious:
        return "urgent", "Serious wording. A person should read this first."
    if category == "complaint":
        if info["urgency"] or flags["accusation"]:
            return "urgent", "An unhappy customer who may not wait."
        return "high", "Complaints go near the top."
    if category == "needs_human" and flags["sounds_like_complaint"]:
        if info["urgency"] or flags["accusation"]:
            return "urgent", "It may be an unhappy customer who may not wait."
        return "high", "It may be a complaint."
    if category == "change_cancel":
        return "high", "Needs an answer before the parcel leaves."
    if category == "payment" and flags["payment_claimed"]:
        return "high", "Money may have been sent and needs checking."
    if flags["overdue"]:
        return "high", "The customer says it has not arrived."
    if info["urgency"]:
        return "high", f"The customer {info['urgency'][0]}."
    if category == "product_question" or flags["delivery_general"]:
        return "low", "A general question with no order at risk."
    return "normal", "Nothing urgent found."


def triage(text, sender="", category=None, classifier=None):
    """category is set only when a person has corrected the tool.

    classifier is the optional trained model. It takes a message and returns
    (category, score, cutoff). It replaces the phrase score only: the checks that
    send serious, unreadable or very large messages to a person always run first.
    """
    text = text.strip()
    info = extract(text, sender)
    scores, why, keep = score(text, info)
    language = language_of(text)
    ranked = sorted(TIE_ORDER, key=lambda c: (-scores[c], TIE_ORDER.index(c)))
    best = ranked[0]
    confidence = confidence_of(scores, best)
    reasons = {w["reason"] for rows in why.values() for w in rows}

    human, serious = [], False
    for rx, reason, is_serious in HUMAN:
        if rx.search(text):
            human.append(reason)
            serious = serious or is_serious
    if MEDIA.match(text):
        human.append("is only a voice note, photo or file, which this tool cannot read")
    if language == "urdu_script":
        human.append("is in Urdu script, which these rules do not read")
    if keep:
        human.append("asks you not to cancel, so read it closely")
    if any((i["quantity"] or 0) > BULK_QUANTITY for i in info["items"]):
        human.append("asks for a very large quantity")
    by_model, cutoff = False, HUMAN_BELOW
    if classifier and not human and text:
        best, confidence, cutoff = classifier(text)
        by_model = True
        if best == "needs_human":
            human.append("does not look like an order, payment, delivery, change, complaint or product message")
        elif confidence < cutoff:
            human.append("is not clear enough for the trained model to place")
    elif not human and confidence < HUMAN_BELOW:
        human.append("does not match any category clearly enough")

    chosen = category or ("needs_human" if human else best)
    flags = {
        "payment_claimed": bool({"says money was sent", "mentions proof of payment"} & reasons),
        "delivery_general": chosen == "delivery" and not info["order_number"] and not (
            {"asks where the parcel is", "says it has not arrived", "mentions the parcel"} & reasons)
            and bool(info["city"] or {"asks about delivery terms", "asks where you deliver"} & reasons),
        "sounds_like_complaint": scores["complaint"] >= 4,
        "overdue": "says it has not arrived" in reasons,
        "accusation": "accuses the shop of cheating" in reasons,
        "damaged": "says the item is damaged" in reasons or "says the wrong item came" in reasons,
        "vague_change": chosen == "change_cancel" and "asks to cancel" not in reasons and not (
            info["items"] or info["address"] or info["phone"] or re.search(r"\b(?:size|colou?r|address|number)\b", text, re.I)),
        "vague_complaint": chosen == "complaint" and not (
            {"says the item is damaged", "says the wrong item came", "says what came is not what they ordered", "reports a problem with what arrived", "says it has not arrived"} & reasons),
    }
    missing = missing_for(chosen, info, flags)
    priority, priority_reason = priority_of(chosen, info, flags, serious)
    also = [c for c in ranked if c != chosen and scores[c] >= 3
            and (c != "new_order" or (info["items"] and not info["order_number"]))]
    notes = []
    if info["phone_partial"]:
        notes.append("A phone number looks cut short or mistyped.")
    if flags["payment_claimed"]:
        notes.append("The payment is the customer's claim. Check your own account.")
    if language == "urdu_script" or MEDIA.match(text):
        notes.append("Details below may be incomplete.")

    return {
        "text": text, "sender": sender, "language": language,
        "category": chosen, "category_label": CATEGORIES[chosen],
        "set_by_person": bool(category), "by_model": by_model and not category,
        "confidence": confidence,
        "confidence_label": "strong" if confidence >= max(0.75, cutoff) else "fair" if confidence >= cutoff else "weak",
        "priority": priority, "priority_reason": priority_reason,
        "why": why.get(chosen, []), "human_reasons": human,
        "also": [CATEGORIES[c] for c in also],
        "best_guess": CATEGORIES[best] if human and best != "needs_human" and (by_model or scores[best] >= 2) else None,
        "extracted": info, "missing": missing, "notes": notes,
        "draft": draft(chosen, info, missing, language, flags),
    }
