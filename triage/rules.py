"""The phrases that point to each category, with a weight and a plain reason."""
import re

CATEGORIES = {
    "new_order": "New order",
    "payment": "Payment",
    "delivery": "Delivery question",
    "change_cancel": "Change or cancel",
    "complaint": "Complaint",
    "product_question": "Product question",
    "needs_human": "Needs a human",
}

NOT_YET = r"(?:abhi ta[ck] |ab ta[ck] )?(?:nahi|nahin|nhi|ni) (?:aya|aaya|aayi|ayi|mila|mili|pohn?cha|pohan?cha|deliver)"

RULES = [
    ("new_order", 3, r"\b(?:order (?:karna|krna|dena|likh|note|book|place)|(?:want|like) to order|place (?:an|my) order|new order|order book)\b", "asks to place an order"),
    ("new_order", 3, r"\b(?:chah?i?ye?|chahi?yen|chaiye|chahye|chahie|i want|i need|we need|manga?wan[ai])\b", "says they want something"),
    ("new_order", 2, r"\b(?:bhej (?:dein|do|den|dain)|bhijwa|book kar|send me|pack kar)\b", "asks for something to be sent"),
    ("payment", 4, r"\b(?:payment (?:(?:kar|kr|bhej) (?:di|dia|diya|chuk\w*)|ho (?:gayi|gai|chuki)|done|sent|made)|paid|transferr?ed|transfer (?:(?:kar|kr) (?:di\w*|chuk\w*)|ho (?:gay\w*|gaya))|(?:pais[ay]|paise|raqam|amount|rs|rupees)\s?(?:(?:bhej|send kar|transfer kar|jama kar?wa?) (?:di\w*|chuk\w*)|sent|transferred)|sent (?:the )?(?:payment|money|(?:rs\.? ?|pkr ?)?\d[\d,]{2,}))", "says money was sent"),
    ("payment", 4, r"\b(?:account (?:number|no|details?|title)|how (?:to|do i|can i) pay|payment (?:kaise|kese|kahan|karn[iy])|advance (?:kitna|dena))\b", "asks how to pay"),
    ("payment", 3, r"\b(?:cod|cash on delivery) (?:available|hai|h|hota|ho|mil|possible)\b|\bdo you (?:have|offer|take) (?:cod|cash on delivery)\b", "asks about cash on delivery"),
    ("payment", 2, r"\b(?:jazz ?cash|easy ?pais[ae]|raast|bank transfer|ibft)\b", "names a payment method"),
    ("payment", 2, r"\b(?:tid|trx|transaction)\b|\b(?:payment|transfer) (?:ka |ki )?(?:screenshot|receipt|slip)\b|\bscreenshot (?:bhej|attached|sent)", "mentions proof of payment"),
    ("delivery", 4, r"\b(?:where is|where's|track(?:ing)?|status|any update|update on|kahan (?:hai|he|h|poha?n?cha|tak)|kidhar hai)\b", "asks where the parcel is"),
    ("delivery", 4, r"\bkab (?:tak |ta[ck] )?(?:\w+ )?(?:aye|aaye|ayega|aye?ga|milega|mile ga|mile|pohn?ch|deliver|ponch)|\bwhen will\b|\bkitn[ey] din|\bhow (?:long|many days)\b", "asks when it will arrive"),
    ("delivery", 5, r"\bdelivery (?:charges?|fee|cost|free|time)\b|\bfree delivery\b|\bshipping\b", "asks about delivery terms"),
    ("delivery", 4, r"\b(?:do you deliver|deliver (?:kart?e|krte|hota|ho (?:jaye|sakta)|in|to)|delivery (?:hoti|hai|hogi|ho gi|available|in))\b", "asks where you deliver"),
    ("delivery", 1, r"\b(?:parcel|rider|courier|dispatch(?:ed)?|tracking)\b", "mentions the parcel"),
    ("delivery", 3, r"\b" + NOT_YET + r"\b|\b(?:not|hasn'?t|haven'?t|still) (?:yet )?(?:received|arrived|waiting|got)\b", "says it has not arrived"),
    ("change_cancel", 4, r"\bcancel\b", "asks to cancel"),
    ("change_cancel", 4, r"\b(?:change|tabdeel|badal|exchange|update (?:my|the)|replace)\b", "asks to change something"),
    ("change_cancel", 4, r"\baddress (?:ghalat|galat|wrong)|\bwrong address\b", "says the address is wrong"),
    ("change_cancel", 3, r"\b(?:instead of|ki jaga?h|ki bajaye|ke bajaye)\b", "wants one thing in place of another"),
    ("change_cancel", 4, r"\b(?:add (?:one|1|kar|ek|aik|bhi)|also add|(?:order|us) (?:mein|me|main) (?:ek|aik|\d) aur)\b", "wants to add to an order"),
    ("complaint", 4, r"\b(?:damaged?|broken|toot[aiey]+|phat[aiey]+|torn|stains?|daagh?|kharab|defective|faulty)\b", "says the item is damaged"),
    ("complaint", 4, r"\b(?:wrong (?:item|size|colou?r|product|order|suit|parcel|thing)|(?:ghalat|galat|glt) (?:item|size|colou?r|cheez|suit|parcel|order|bhej))", "says the wrong item came"),
    ("complaint", 4, r"\b(?:ordered|order kiy[ae])\b[^.\n]{0,40}\b(?:but|lekin|magar)\b", "says what came is not what they ordered"),
    ("complaint", 4, r"\b(?:refund|money back|pais[aey] (?:wapis|wapas|return))\b", "asks for money back"),
    ("complaint", 3, r"\b(?:return kar|return (?:it|this)|wapis kar|wapas kar|rang (?:utar|nikal)|colou?r (?:fade|bleed|utar)|missing (?:from|in|item|tha|thi))", "reports a problem with what arrived"),
    ("complaint", 4, r"\b(?:complain(?:t|ing)?|shikaya?t|worst|terrible|disappoint(?:ed|ing)|bakwas|ghatiya|bekaar|bekar|pathetic|unacceptable)\b", "sounds unhappy"),
    ("complaint", 4, r"\b(?:fraud|scam|dhok[ae]|cheat(?:ed|ing)?|looters?|chor)\b", "accuses the shop of cheating"),
    ("complaint", 2, r"\b(?:no ?(?:one|body) (?:is )?(?:reply|answer)|jawab nahi|reply nahi|koi reply|(?:third|3rd|teesri) (?:time|dafa|baar))", "says nobody answered"),
    ("product_question", 3, r"\b(?:price|kitn[aey] k[aiey]|rate|qeemat|how much)\b", "asks the price"),
    ("product_question", 3, r"\b(?:available|in stock|stock (?:mein|me|main|hai)|mil jaye|restock)\b|\bdo you have\b", "asks if it is available"),
    ("product_question", 3, r"\b(?:pics?|pictures?|photos?|tasveer|catalogue|design) (?:dikha|bhej|send|share|please|hain|mil)|\b(?:show|send) (?:me )?(?:the )?(?:pics?|pictures?|photos?|designs?)|\b(?:which|what|kon ?s[ae]y?|kaun ?s[ae]y?) (?:colou?rs?|sizes?|designs?)", "wants to see options"),
]
RULES = [(c, w, re.compile(rx, re.I), why) for c, w, rx, why in RULES]

DONT_CANCEL = re.compile(r"\b(?:do not|don'?t|dont|please not) cancel\b|\bcancel (?:mat|na|nahi|nahin|nhi)\b", re.I)

# Any one of these sends the message straight to a person.
HUMAN = [
    (re.compile(r"\b(?:police|court|lawyer|legal|vakeel|fia|cyber ?crime|consumer (?:court|protection))\b", re.I), "mentions legal action", True),
    (re.compile(r"\b(?:allerg(?:y|ic)|rash|injur(?:y|ed)|hospital|bleeding|zakhm|zakhmi)\b", re.I), "mentions an injury or reaction", True),
    (re.compile(r"\b(?:wholesale|reseller|bulk|franchise)\b", re.I), "looks like a bulk or business enquiry", False),
    (re.compile(r"\b(?:call me|call kar|call kr|baat karni|talk to (?:the )?(?:owner|manager|someone)|owner se|manager se)\b", re.I), "asks to talk to someone", False),
]
MEDIA = re.compile(r"^\W*(?:voice (?:note|message)|audio|image|photo|video|sticker|document|media) ?(?:omitted|attached)?(?:\s*\(?\d+:\d\d\)?)?\W*$", re.I)
URDU_SCRIPT = re.compile(r"[\u0600-\u06FF]")
ROMAN_URDU = re.compile(
    r"\b(?:hai|hain|chah?i?ye?|chahye|chaiye|mujhe|mujhay|mera|meri|mere|ka|ki|ke|ko|kar|karna|krna|kr|dein|nahi|nahin|nhi|"
    r"aur|kab|kya|kitne|kitna|kitni|bhej|bhai|baji|ap|aap|mein|tak|abhi|jaldi|wala|wali|ek|aik|teen|raha|rahi|gaya|gayi|"
    r"hoga|hogi|lene|leni|lena|pe?hle|dekh|batao|chuka|ga|gi|diya|di|dia|kal|aaj|naam|pata|wapis|kahan|bohat|sab|yeh|ye|tha|thi|assalam|salam|ho|hui|hua)\b", re.I)
