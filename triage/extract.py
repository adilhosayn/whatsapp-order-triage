"""Pull out only what the customer actually typed. When unsure, leave it blank."""
import json
import re
from pathlib import Path

CATALOGUE = json.loads(
    (Path(__file__).parent.parent / "data" / "catalogue.json").read_text(encoding="utf-8")
)

COLOURS = {
    "black": "black", "kala": "black", "kali": "black", "kaala": "black", "kaali": "black",
    "white": "white", "safed": "white", "safaid": "white",
    "red": "red", "laal": "red", "lal": "red", "maroon": "maroon",
    "blue": "blue", "neela": "blue", "neeli": "blue", "navy": "navy",
    "green": "green", "hara": "green", "hari": "green",
    "pink": "pink", "gulabi": "pink", "yellow": "yellow", "peela": "yellow", "peeli": "yellow",
    "golden": "golden", "beige": "beige", "grey": "grey", "brown": "brown", "mustard": "mustard",
}
COLOUR_RE = "|".join(sorted(COLOURS, key=len, reverse=True))
SIZE_WORDS = {"small": "S", "medium": "M", "large": "L", "extra large": "XL",
              "s": "S", "m": "M", "l": "L", "xl": "XL"}
NUMBERS = {"a": 1, "an": 1, "one": 1, "ek": 1, "aik": 1, "two": 2, "do": 2, "three": 3, "teen": 3,
           "four": 4, "char": 4, "chaar": 4, "five": 5, "panch": 5, "paanch": 5, "six": 6}
NUM_RE = r"\d{1,3}|" + "|".join(sorted(NUMBERS, key=len, reverse=True))
# "bhej do", "kar do" mean "send it", "do it". That "do" is not the number two.
VERB_BEFORE_DO = re.compile(r"\b(?:kar|kr|bhej|bhijwa|de|bata|likh|dikha|rakh|laga|nikal|we|you|i|they|how)\s+$", re.I)

UNIT = r"(?:x|pcs?|pieces?|adad|pairs?|jor[ai])"
DESC = rf"(?:(?:extra large|small|medium|large|xl|size \w+|{COLOUR_RE}|colou?r|wal[aie]|cotton)\s+)"
LEAD_RE = re.compile(rf"(?:\b(?P<num>{NUM_RE})\s*(?:{UNIT}\s+)?)?(?P<desc>{DESC}{{0,4}})$", re.I)
TRAIL_QTY_RE = re.compile(rf"(?:\b(?:x|qty|quantity)\s*[:=]?\s*(?P<a>\d{{1,3}})\b|(?<!size )\b(?P<b>{NUM_RE})\s*(?:pcs?|pieces?|adad|pairs?|chah?i?ye?|chahiyen)\b)", re.I)

CITIES = {
    "lahore": "Lahore", "lhr": "Lahore", "karachi": "Karachi", "khi": "Karachi",
    "islamabad": "Islamabad", "isb": "Islamabad", "rawalpindi": "Rawalpindi", "pindi": "Rawalpindi",
    "faisalabad": "Faisalabad", "fsd": "Faisalabad", "multan": "Multan", "peshawar": "Peshawar",
    "quetta": "Quetta", "sialkot": "Sialkot", "gujranwala": "Gujranwala", "hyderabad": "Hyderabad",
    "bahawalpur": "Bahawalpur", "sargodha": "Sargodha", "abbottabad": "Abbottabad", "gujrat": "Gujrat",
    "sahiwal": "Sahiwal", "sukkur": "Sukkur", "mardan": "Mardan",
}
CITY_RE = re.compile(r"\b(" + "|".join(sorted(CITIES, key=len, reverse=True)) + r")\b", re.I)
AREA_START = re.compile(
    r"\b(?:(?:house|flat|makan|apartment|office|shop)\s*(?:no\.?|number|#)?\s*[:#]?\s*\w*\d\w*"
    r"|(?:street|gali|st)\s*(?:no\.?|number|#)?\s*\d+|(?:phase|sector)\s+\w*\d\w*|\w{1,2}\s+block\b|block\s+\w{1,3}\b"
    r"|dha\b|gulberg|gulshan|johar town|model town|bahria town|satellite town|saddar|clifton|cantt|mohall?ah?\b"
    r"|near\s+\w+|\w+\s+(?:road|colony)\b)", re.I)
ADDRESS_LABEL = re.compile(r"\b(?:address|pata|deliver(?:y)? (?:to|at)|ship to)\s*(?:hai|is|ye hai)?\s*[:=,]?\s*(?P<rest>[^\n]+)", re.I)
ADDRESS_END = re.compile(r"[\n.;!?]|\b(?:phone|mobile|contact|number|num|naam|name|jaldi|urgent|please|plz|pls|cod|cash on|payment|kab|size|main|mein|delivery)\b|(?:\+92|0092|\b0)\s?3\d", re.I)

PHONE_RE = re.compile(r"(?<!\d)(?:\+?92|0092|0)?[\s-]?(3\d{2})[\s-]?(\d{3})[\s-]?(\d{4})(?!\d)")
PARTIAL_PHONE_RE = re.compile(r"(?<!\d)(?:0|\+?92\s?)3\d{2}[\s-]?\d{3,6}(?!\d)")
ORDER_RE = re.compile(r"(?:\border\s*(?:no\.?|number|num|id)?\s*(?:is|hai)?\s*[:#]?\s*|#\s?)(\d{3,6})\b", re.I)
REF_RE = re.compile(r"\b(?:tid|trx(?:\s?id)?|transaction\s*(?:id|no\.?|number)?|ref(?:erence)?(?:\s*(?:no\.?|number|id))?)\s*(?:is|hai)?\s*[:#]?\s*((?=\w*\d)[A-Za-z0-9]{6,20})\b", re.I)
AMOUNT_RE = re.compile(r"(?:\b(?:rs|pkr)\.?\s*([\d,]{3,9})\b|\b([\d,]{3,9})\s*(?:rs\b|rupees|rupay|pkr|/-)|\b(\d{1,3}(?:\.\d)?)\s?k\b)", re.I)
METHODS = [("JazzCash", r"jazz ?cash"), ("Easypaisa", r"easy ?pais[ae]"),
           ("Cash on delivery", r"\bcod\b|cash on delivery"),
           ("Bank transfer", r"bank transfer|\bibft\b|raast|meezan|hbl\b|bank (?:mein|me|main)")]
URGENCY = [
    (r"\b(?:urgent(?:ly)?|asap|emergency)\b", "says it is urgent"),
    (r"\b(?:jaldi|jldi|foran|fauran)\b", "asks for it quickly"),
    (r"\b(?:aaj hi|aaj chahi?ye|today itself|by today|need (?:it|this) today)\b", "wants it today"),
    (r"\b(?:kal tak|kal chahi?ye|by tomorrow|need (?:it|this) tomorrow)\b", "wants it by tomorrow"),
    (r"\b(?:(?:before|by) (?:eid|friday|saturday|sunday|monday|the wedding)|(?:eid|shaa?di|mehndi|jum(?:a|ma)|friday|sunday) se pe?hle)\b", "has a date to meet"),
]
NAME_RES = [
    re.compile(r"\b(?:my name is|this is|mera naam|name|naam)\s*[:=]?\s*(?P<n>[A-Za-z]+(?:[ \t]+[A-Za-z]+)?)", re.I),
]
NOT_NAMES = {"hai", "he", "aur", "and", "is", "from", "number", "phone", "address", "se", "the", "a", "an", "my",
             "your", "very", "not", "wrong", "mobile", "order", "urgent", "bohat", "kya", "ka", "ki", "pata", "for",
             "to", "too", "about", "regarding", "in", "on", "so", "what", "really", "third", "second", "last", "h",
             "main", "mein", "i", "unacceptable", "ridiculous", "bad", "still", "house", "contact", "ye", "yeh"}


def _qty(raw, before):
    if raw is None:
        return None
    raw = raw.lower()
    if raw == "do" and VERB_BEFORE_DO.search(before):
        return None
    value = int(raw) if raw.isdigit() else NUMBERS[raw]
    return value if value > 0 else None


def _variant(text, sizes):
    colour = re.search(rf"\b({COLOUR_RE})\b", text, re.I)
    size = None
    if sizes and sizes[0].isdigit():
        found = re.search(r"(?<!\d)(" + "|".join(sizes) + r")(?!\d)", text)
        size = found.group(1) if found else None
    elif sizes:
        found = re.search(r"\bsize\s*[:=]?\s*(extra large|small|medium|large|xl|s|m|l)\b|\b(extra large|small|medium|large)\b", text, re.I)
        if found:
            size = SIZE_WORDS[(found.group(1) or found.group(2)).lower()]
        else:
            found = re.search(r"\b(XL|S|M|L)\b(?! block)", text)
            size = found.group(1) if found else None
    return (COLOURS[colour.group(1).lower()] if colour else None), size


def items(text):
    hits, taken = [], []
    for product in CATALOGUE["items"]:
        for alias in product["aliases"]:
            for m in re.finditer(rf"\b(?:{alias})\b", text, re.I):
                if not any(m.start() < e and s < m.end() for s, e in taken):
                    taken.append(m.span())
                    hits.append((m.start(), m.end(), product))
    hits.sort(key=lambda h: h[0])
    leads = [LEAD_RE.search(text[:start]) for start, _, _ in hits]

    found = []
    for i, (start, end, product) in enumerate(hits):
        lead = leads[i]
        sizes = product["sizes"]
        stop = min(leads[i + 1].start() if i + 1 < len(hits) else len(text), end + 45)
        tail = re.split(r"\b(?:aur|and|address|house|flat|naam|name)\b|&|\+|\n\s*\n|(?:\+92|\b0)3\d\d", text[end:stop], flags=re.I)[0]
        qty = _qty(lead.group("num"), text[:lead.start()])
        colour, size = _variant(lead.group("desc") or "", sizes)
        if qty is not None and lead.group("num") in sizes:  # "38 khussa" is a size
            size, qty = lead.group("num"), None
        if re.search(r"\bsize\s+$", text[:lead.start()], re.I) and lead.group("num"):
            qty = None
        t_colour, t_size = _variant(tail, sizes)
        if qty is None:
            m = TRAIL_QTY_RE.search(tail)
            if m:
                qty = _qty(m.group("a") or m.group("b"), tail[:m.start()])
                if qty is not None and str(qty) in sizes:
                    qty = None
        row = {"id": product["id"], "name": product["name"], "quantity": qty,
               "colour": colour or t_colour, "size": size or t_size, "needs_size": bool(sizes),
               "price": product["price"]}
        twin = next((r for r in found if r["id"] == row["id"]), None)
        if twin and qty is None:  # the same item mentioned again, not a second line
            twin["colour"] = twin["colour"] or row["colour"]
            twin["size"] = twin["size"] or row["size"]
            continue
        if twin and twin["quantity"] is None and not (twin["colour"] or twin["size"]):
            twin.update(row)
            continue
        found.append(row)
    return found


def phone(text):
    m = PHONE_RE.search(REF_RE.sub(" ", text))
    return "0" + "".join(m.groups()) if m else None


def _name(text):
    for rx in NAME_RES:
        for m in rx.finditer(text):
            words = []
            for w in m.group("n").split():
                if w.lower() in NOT_NAMES or w.lower() in CITIES:
                    break
                words.append(w)
            if words and len(words[0]) > 2:
                return " ".join(words).title()
    return None


def _address(text):
    def clean(chunk):
        end = ADDRESS_END.search(chunk)
        return (chunk[:end.start()] if end else chunk).strip(" ,:")

    label = ADDRESS_LABEL.search(text)
    if label:
        value = clean(label.group("rest"))
        if len(value) > 5 and CITY_RE.sub("", value).strip(" ,?") and (AREA_START.search(value) or CITY_RE.search(value)):
            return value
    m = AREA_START.search(text)
    if m:
        value = clean(text[m.start():])
        return value if len(value) > 4 else None
    return None


def extract(text, sender=""):
    amount = None
    m = AMOUNT_RE.search(text)
    if m:
        raw = m.group(1) or m.group(2)
        amount = int(raw.replace(",", "") or 0) if raw else int(float(m.group(3)) * 1000)
    number = phone(text)
    order, ref, city = ORDER_RE.search(text), REF_RE.search(text), CITY_RE.search(text)
    return {
        "name": _name(text),
        "phone": number or phone(sender),
        "phone_partial": bool(not number and not REF_RE.search(text) and PARTIAL_PHONE_RE.search(text)),
        "items": items(text),
        "address": _address(text),
        "city": CITIES[city.group(1).lower()] if city else None,
        "order_number": order.group(1) if order else None,
        "amount": amount or None,
        "payment_method": next((n for n, rx in METHODS if re.search(rx, text, re.I)), None),
        "payment_reference": ref.group(1) if ref else None,
        "urgency": [label for rx, label in URGENCY if re.search(rx, text, re.I)],
    }
