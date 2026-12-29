import json
import re
import unittest
from pathlib import Path

from triage import triage
from triage.paste import split_messages

DATA = Path(__file__).parent.parent / "data"


def load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


class ClearOrder(unittest.TestCase):
    def setUp(self):
        self.r = triage("Assalam o alaikum, mujhe 2 black kurti medium size aur 1 khussa size 38 chahiye.\n"
                        "Naam: Ayesha Khan\nAddress: House 14, Street 7, Johar Town, Lahore\n0300 0000014")

    def test_category_and_nothing_missing(self):
        self.assertEqual(self.r["category"], "new_order")
        self.assertEqual(self.r["missing"], [])
        self.assertEqual(self.r["confidence_label"], "strong")

    def test_items(self):
        rows = [(i["quantity"], i["colour"], i["size"], i["id"]) for i in self.r["extracted"]["items"]]
        self.assertEqual(rows, [(2, "black", "M", "cotton_kurti"), (1, None, "38", "khussa")])

    def test_contact(self):
        x = self.r["extracted"]
        self.assertEqual((x["name"], x["phone"], x["city"]), ("Ayesha Khan", "03000000014", "Lahore"))
        self.assertEqual(x["address"], "House 14, Street 7, Johar Town, Lahore")

    def test_draft_uses_the_same_language(self):
        self.assertEqual(self.r["language"], "roman_urdu")
        self.assertIn("shukriya", self.r["draft"])


class Payment(unittest.TestCase):
    def test_claim(self):
        r = triage("Bhai order 1042 ki payment kar di hai jazzcash se, Rs 4,500. TID 00451278963")
        x = r["extracted"]
        self.assertEqual((r["category"], r["priority"], r["missing"]), ("payment", "high", []))
        self.assertEqual((x["order_number"], x["amount"], x["payment_method"], x["payment_reference"]),
                         ("1042", 4500, "JazzCash", "00451278963"))
        self.assertTrue(any("claim" in n for n in r["notes"]))

    def test_wanting_to_pay_is_not_a_claim(self):
        r = triage("account number send kar dein easypaisa ka, payment karni hai")
        self.assertEqual((r["category"], r["priority"], r["missing"]), ("payment", "normal", []))

    def test_reference_is_not_a_phone_number(self):
        self.assertIsNone(triage("paid, TID 3001234567")["extracted"]["phone"])


class Complaint(unittest.TestCase):
    def test_damaged(self):
        r = triage("Order #1031 ka suit phata hua nikla hai, bohat disappointed hun. Mujhe refund chahiye")
        self.assertEqual((r["category"], r["priority"]), ("complaint", "high"))
        self.assertIn("photo", r["draft"])

    def test_angry_and_rushed_is_urgent(self):
        r = triage("3rd time msg kar rahi hun koi reply nahi. ye fraud hai kya?? paise wapis karo jaldi")
        self.assertEqual((r["category"], r["priority"]), ("complaint", "urgent"))
        self.assertIn("order number", r["missing"])


class IncompleteOrder(unittest.TestCase):
    def test_asks_for_what_is_missing(self):
        r = triage("kurti chahiye black wali")
        self.assertEqual(r["category"], "new_order")
        self.assertEqual(r["missing"], ["quantity", "size", "name", "phone", "address", "city"])

    def test_short_phone_is_flagged_not_used(self):
        r = triage("1 garam chadar chahiye 0300000008")
        self.assertIsNone(r["extracted"]["phone"])
        self.assertIn("phone", r["missing"])
        self.assertTrue(any("phone number" in n for n in r["notes"]))


class NeedsHuman(unittest.TestCase):
    def check(self, text):
        r = triage(text)
        self.assertEqual(r["category"], "needs_human", text)
        self.assertTrue(r["human_reasons"])
        return r

    def test_unclear(self):
        for text in ("wo kal wala kaam ho gaya kya", "ok", "?", "[voice note 0:42]"):
            self.check(text)

    def test_urdu_script(self):
        self.check("مجھے دو سوٹ چاہییں")

    def test_serious_wording_wins_over_everything(self):
        r = self.check("I got a rash from the dupatta and I am going to consumer court")
        self.assertEqual(r["priority"], "urgent")

    def test_do_not_cancel_is_not_a_cancel(self):
        self.check("please don't cancel my order 1039")
        self.check("order 1039 cancel mat karna")

    def test_very_large_order(self):
        self.check("60 suits chahiye")


class OtherCategories(unittest.TestCase):
    def test_late_parcel(self):
        r = triage("order no 1038 kab tak milega? abhi tak nahi aya")
        self.assertEqual((r["category"], r["priority"], r["missing"]), ("delivery", "high", []))

    def test_general_delivery_question(self):
        r = triage("Do you deliver to Quetta?")
        self.assertEqual((r["category"], r["priority"], r["missing"]), ("delivery", "low", []))
        self.assertEqual(r["language"], "english")
        self.assertIsNone(r["extracted"]["address"])

    def test_cancel_and_change(self):
        self.assertEqual(triage("Please order 1044 cancel kar dein")["category"], "change_cancel")
        self.assertEqual(triage("order 1040 mein size change karna hai")["category"], "change_cancel")

    def test_price_question(self):
        r = triage("Lawn suit kitne ka hai?")
        self.assertEqual(r["category"], "product_question")
        self.assertIn("4,500", r["draft"])


class Quantities(unittest.TestCase):
    def rows(self, text):
        return [(i["quantity"], i["id"]) for i in triage(text)["extracted"]["items"]]

    def test_do_as_a_verb_is_not_two(self):
        self.assertEqual(self.rows("mujhe bhej do kurti"), [(None, "cotton_kurti")])
        self.assertEqual(self.rows("do kurti chahiye"), [(2, "cotton_kurti")])

    def test_the_three_in_three_piece_is_not_a_quantity(self):
        self.assertEqual(self.rows("3 piece suit chahiye"), [(None, "lawn_suit")])
        self.assertEqual(self.rows("3 piece suit 2 pcs"), [(2, "lawn_suit")])

    def test_shoe_size_is_not_a_quantity(self):
        self.assertEqual(self.rows("size 38 khussa chahiye"), [(None, "khussa")])
        self.assertEqual(self.rows("khussa 38 chahiye"), [(None, "khussa")])

    def test_number_after_the_item(self):
        self.assertEqual(self.rows("kurti x2 aur jhumka 3 pair"), [(2, "cotton_kurti"), (3, "jhumka")])

    def test_same_item_in_two_colours(self):
        self.assertEqual(self.rows("1 black kurti aur 2 white kurti"), [(1, "cotton_kurti"), (2, "cotton_kurti")])


class Drafts(unittest.TestCase):
    def test_no_draft_promises_something_the_tool_cannot_know(self):
        promises = re.compile(r"payment received|have received|mil gayi|is confirmed|refund (?:will|has)|"
                              r"has been (?:cancel|dispatch|book|chang)|is in stock|will arrive", re.I)
        for row in load("samples") + load("holdout"):
            self.assertIsNone(promises.search(triage(row["text"], row["sender"])["draft"]), row["text"])

    def test_person_can_correct_the_category(self):
        r = triage("ok", category="complaint")
        self.assertTrue(r["set_by_person"])
        self.assertIn("order number", r["missing"])


class Samples(unittest.TestCase):
    def test_every_sample_matches_its_label(self):
        for row in load("samples"):
            with self.subTest(row["text"]):
                self.assertEqual(triage(row["text"], row["sender"])["category"], row["expect"])

    def test_holdout_misses_go_to_a_person_not_to_a_wrong_pile(self):
        for row in load("holdout"):
            with self.subTest(row["text"]):
                self.assertIn(triage(row["text"], row["sender"])["category"], (row["expect"], "needs_human"))


class Paste(unittest.TestCase):
    def test_one_message(self):
        self.assertEqual(split_messages("kurti chahiye\nblack", "Hina"), [{"sender": "Hina", "text": "kurti chahiye\nblack"}])

    def test_copied_block(self):
        block = "[10:15 AM, 12/29/2026] Hina: kurti chahiye\nblack wali\n[10:16 AM, 12/29/2026] Bilal: paid"
        self.assertEqual(split_messages(block), [{"sender": "Hina", "text": "kurti chahiye\nblack wali"},
                                                 {"sender": "Bilal", "text": "paid"}])

    def test_exported_block(self):
        self.assertEqual(split_messages("12/29/26, 10:15 AM - Hina: salam")[0], {"sender": "Hina", "text": "salam"})

    def test_empty(self):
        self.assertEqual(split_messages("  \n "), [])
