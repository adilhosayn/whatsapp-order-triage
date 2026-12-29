"""Suggested replies. These are drafts for a person to read, edit and approve.

A draft must never claim that a payment arrived, stock is reserved, a refund is
agreed or a parcel is on its way. The tool cannot know any of that.
"""

ASK = {
    "item": ("which item you would like", "kaun sa item chahiye"),
    "quantity": ("how many you need", "kitne chahiye"),
    "size": ("the size", "size"),
    "name": ("your full name", "aap ka poora naam"),
    "phone": ("a contact number", "contact number"),
    "address": ("your house and street address", "ghar aur gali ka address"),
    "city": ("your city", "shehar ka naam"),
    "order number": ("your order number", "order number"),
    "amount": ("the amount you sent", "kitni raqam bheji"),
    "transaction reference": ("the transaction reference", "transaction ID"),
    "what to change": ("what you would like changed", "kya change karna hai"),
    "what went wrong": ("what went wrong", "masla kya hai"),
}


def describe(item):
    bits = [f"{item['quantity']} x" if item["quantity"] else "", item["colour"] or "", item["name"]]
    line = " ".join(b for b in bits if b)
    return line + (f" (size {item['size']})" if item["size"] else "")


def _join(parts, word):
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + f" {word} " + parts[-1]


def draft(category, info, missing, language, flags):
    ur = language == "roman_urdu"
    pick = lambda en, urdu: urdu if ur else en
    first = (info["name"] or "").split(" ")[0]
    lines = [f"Assalam o alaikum{' ' + first if first else ''},"]
    listed = _join([describe(i) for i in info["items"]], pick("and", "aur")) if info["items"] else ""
    order = f" {info['order_number']}" if info["order_number"] else ""

    if category == "new_order":
        lines.append(pick("thank you for your message.", "message ka shukriya."))
        if listed:
            lines.append(pick(f"I have noted: {listed}.", f"Main ne ye note kiya hai: {listed}."))
    elif category == "payment":
        if flags["payment_claimed"]:
            lines.append(pick("thank you for letting us know. We will check the payment on our side and then confirm with you.",
                              "batane ka shukriya. Hum apni taraf payment check kar ke aap ko confirm karein ge."))
        else:
            lines.append(pick("thank you for asking. Someone from the shop will send you the correct payment details here.",
                              "poochne ka shukriya. Shop se koi aap ko yahan sahi payment details bhej de ga."))
    elif category == "delivery":
        if flags["delivery_general"]:
            where = f" {info['city']}" if info["city"] else ""
            lines.append(pick(f"thank you for asking. We will check delivery{' to' + where if where else ''} and the charges, then let you know.",
                              f"poochne ka shukriya. Hum{where} delivery aur charges check kar ke aap ko batate hain."))
        else:
            lines.append(pick(f"thank you for your message. We will check where your order{order} is and update you.",
                              f"message ka shukriya. Hum aap ka order{order} check kar ke update dete hain."))
    elif category == "change_cancel":
        lines.append(pick(f"thank you for telling us. We will check if your order{order} has left the shop before we change anything, then confirm with you.",
                          f"batane ka shukriya. Hum pehle check karein ge ke aap ka order{order} nikal to nahi gaya, phir aap ko confirm karein ge."))
    elif category == "complaint":
        lines.append(pick(f"I am sorry about this. Someone from the shop will look into {'order' + order if order else 'it'} personally and reply to you here.",
                          f"is pareshani ke liye mazrat. Shop se koi{' order' + order if order else ' is'} ko khud dekh kar aap ko yahan jawab de ga."))
        if flags["damaged"]:
            lines.append(pick("If you can, please send a clear photo of the problem.", "Ho sake to masle ki saaf photo bhej dein."))
    elif category == "product_question":
        if listed:
            lines.append(pick("thank you for asking about our", "poochne ka shukriya.") + (f" {_join([i['name'] for i in info['items']], 'and')}." if not ur else ""))
            prices = _join([f"{i['name']} Rs {i['price']:,}" for i in info["items"]], pick("and", "aur"))
            lines.append(pick(f"Our listed price: {prices}.", f"Listed price: {prices}."))
        else:
            lines.append(pick("thank you for asking.", "poochne ka shukriya."))
        lines.append(pick("We will check what is in stock and let you know.", "Hum stock check kar ke aap ko batate hain."))
    else:
        lines.append(pick("thank you for your message. Someone from the shop will read it and reply to you here.",
                          "message ka shukriya. Shop se koi isay parh kar aap ko yahan jawab de ga."))
        return " ".join(lines)

    if missing:
        wanted = _join([ASK[m][1 if ur else 0] for m in missing], pick("and", "aur"))
        lines.append(pick(f"Could you please send us {wanted}?", f"Meherbani kar ke ye bhej dein: {wanted}."))
    if category == "new_order":
        lines.append(pick("We will check stock and confirm before anything is booked.",
                          "Hum stock check kar ke confirm karein ge, us ke baad order book hoga."))
    return " ".join(lines)
