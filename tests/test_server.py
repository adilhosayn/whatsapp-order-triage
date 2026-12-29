import http.client
import json
import threading
import unittest

from run import make_server


class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(0)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def call(self, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        head = {"Content-Type": "application/json", **(headers or {})}
        conn.request("GET" if body is None else "POST", path, None if body is None else json.dumps(body), head)
        res = conn.getresponse()
        raw = res.read()
        conn.close()
        return res.status, json.loads(raw) if "json" in res.getheader("Content-Type") else raw

    def setUp(self):
        self.call("/api/reset", {})

    def test_page_and_samples_load(self):
        self.assertEqual(self.call("/")[0], 200)
        self.assertEqual(len(self.call("/api/queue")[1]["items"]), 24)

    def test_only_listens_on_this_computer(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_paste_then_approve(self):
        status, data = self.call("/api/messages", {"text": "do kurti chahiye", "sender": "Test"})
        self.assertEqual(status, 201)
        row = next(i for i in self.call("/api/queue")[1]["items"] if i["id"] == data["ids"][0])
        self.assertEqual(row["status"], "waiting")
        status, row = self.call(f"/api/items/{row['id']}/approve", {"reply": "Edited by me"})
        self.assertEqual((status, row["status"], row["reply"]), (200, "approved", "Edited by me"))

    def test_changing_category_removes_approval(self):
        self.call("/api/items/1/approve", {"reply": "ok"})
        row = self.call("/api/items/1/category", {"category": "complaint"})[1]
        self.assertEqual((row["status"], row["category"], row["reply"]), ("waiting", "complaint", row["draft"]))

    def test_bad_input_is_refused(self):
        self.assertEqual(self.call("/api/messages", {"text": "  "})[0], 400)
        self.assertEqual(self.call("/api/messages", [1])[0], 400)
        self.assertEqual(self.call("/api/items/1/approve", {"reply": ""})[0], 400)
        self.assertEqual(self.call("/api/items/999/done", {})[0], 404)
        self.assertEqual(self.call("/api/messages", {"text": "a" * 50_000})[0], 413)

    def test_other_websites_are_refused(self):
        self.assertEqual(self.call("/api/queue", headers={"Host": "evil.example"})[0], 403)
        self.assertEqual(self.call("/api/reset", {}, {"Content-Type": "text/plain"})[0], 415)

    def test_files_outside_the_page_are_not_served(self):
        self.assertEqual(self.call("/../run.py")[0], 404)
