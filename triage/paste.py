"""Split a block copied from a chat into separate messages."""
import re

# Shapes people get when they copy several messages, for example:
#   [10:15 AM, 12/29/2026] Ayesha: salam        [29/12/26, 10:15:03] Ayesha: salam
#   12/29/26, 10:15 AM - Ayesha: salam
HEADER = re.compile(
    r"^\u200e?(?:\[(?P<a>[^\]\n]{6,30})\]\s*|(?P<b>\d{1,2}/\d{1,2}/\d{2,4},? \d{1,2}:\d\d(?::\d\d)?(?:\s?[ap]m)?)\s+[-\u2013]\s+)(?P<who>[^:\n]{1,40}):[ \t]?",
    re.I | re.M)


def split_messages(block, sender=""):
    heads = [m for m in HEADER.finditer(block) if re.search(r"\d:\d\d", m.group("a") or m.group("b"))]
    if not heads:
        return [{"sender": sender.strip(), "text": block.strip()}] if block.strip() else []
    out = []
    lead = block[:heads[0].start()].strip()
    if lead:
        out.append({"sender": sender.strip(), "text": lead})
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(block)
        text = block[m.end():end].strip()
        if text:
            out.append({"sender": m.group("who").strip(), "text": text})
    return out
