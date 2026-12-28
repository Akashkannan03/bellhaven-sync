"""End to end: scrape, match, approve through the real review app, re-run."""
import os, sys, tempfile, threading, unittest
from collections import Counter
from pathlib import Path
from werkzeug.serving import make_server
HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
os.environ["CRM_TOKEN"] = "test"
import config, fake_server, scraper, store, pipeline
import app as review
B = "0015QAPLGS3FVYEEEM"

class Flow(unittest.TestCase):
    def setUp(self):
        self.fake = fake_server.make_app()
        self.srv = make_server("127.0.0.1", 0, self.fake, threaded=True)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        config.BASE_URL = f"http://127.0.0.1:{self.srv.server_port}"
        self.tmp = tempfile.TemporaryDirectory(); config.DB_PATH = self.tmp.name + "/t.db"
        self.web = review.app.test_client()
    def tearDown(self): self.srv.shutdown(); self.srv.server_close(); self.tmp.cleanup()
    def queue(self): return store.listing(store.connect(), "pending", "error")
    def decide(self, p, action): self.web.post(f"/decide/{p['key']}", data={"csrf": review.CSRF, "action": action})
    def find(self, text): return next(p for p in self.queue() if text in p["title"])

    def test_classification(self):
        pipeline.run(); q = self.queue()
        self.assertEqual(Counter(p["kind"] for p in q), {"create": 4, "chow_create": 2, "chow_link": 1, "reparent": 4, "update": 5,
                                                         "duplicate": 7, "needs_review": 2, "name_style": 4})
        self.assertEqual({p["location"]["name"] for p in q if p["kind"] == "create"},
                         {"Bellhaven of Batavia", "Bellhaven at Union Square", "Bellhaven of Carlisle", "Amberly Manor"})
        self.assertEqual({p["location"]["city"] for p in q if p["kind"] == "chow_create"}, {"Tiffin", "Marietta"})
        self.assertEqual({p["location"]["city"] for p in q if p["kind"] == "reparent"}, {"Findlay", "Lima", "Zanesville", "Kettering"})
        self.assertEqual(self.find("Owosso duplicates")["account"]["account_id"], "001QU150PM4Z15UA71")
        self.assertEqual(self.fake.writes, [], "pipeline must never write")

    def test_approve_all_then_rerun_is_empty(self):
        old = {i: dict(self.fake.db[i]) for i in ("001U6RW32TY0WSXZZB", "001A34WFSUYHCRBLFT", "001SXSF4ELF0Z2LGDM")}
        pipeline.run()
        self.assertEqual(self.web.get("/").status_code, 200)
        for p in self.queue(): self.decide(p, "approve")
        self.assertEqual(self.queue(), [])
        for i, before in old.items():  # SOP: only the CHOW link may change
            after = self.fake.db[i]
            self.assertEqual([k for k in after if after[k] != before[k]], ["chow_current_account"])
        self.assertEqual(self.fake.db["001SXSF4ELF0Z2LGDM"]["chow_current_account"], "0017JP8Z1UQ763BVK3")
        ours = [a for a in self.fake.db.values() if a["parent_id"] == B and a["status"] == "Active" and not a["chow_current_account"]]
        self.assertEqual({a["name"] for a in ours}, {s[0] for s in self.fake.sites.values()})
        self.assertEqual(len(ours), 35)
        n = len(self.fake.writes); pipeline.run(); pipeline.run()
        self.assertEqual((self.queue(), len(self.fake.writes)), ([], n))
        # Even with local memory lost, the corrected CRM alone produces nothing new
        config.DB_PATH = self.tmp.name + "/fresh.db"; pipeline.run(); self.assertEqual(self.queue(), [])
        for page in ("/", "/history", "/matched"): self.assertEqual(self.web.get(page).status_code, 200)

    def test_rejected_stays_rejected(self):
        pipeline.run(); p = self.find("Grove City"); self.decide(p, "reject"); pipeline.run()
        self.assertNotIn(p["key"], [x["key"] for x in self.queue()]); self.assertEqual(self.fake.writes, [])

    def test_failed_link_retry_does_not_create_twice(self):
        pipeline.run(); p = self.find("Tiffin"); self.fake.fail_patch = True; self.decide(p, "approve")
        self.assertEqual(self.find("Tiffin")["status"], "error"); self.fake.fail_patch = False; self.decide(p, "approve")
        self.assertEqual(sum(w[0] == "POST" for w in self.fake.writes), 1)

    def test_new_balance_blocks_move(self):
        pipeline.run(); p = self.find("Lima"); self.fake.db["001LGFPBJY4N9MB6KL"]["outstanding_ar"] = 10
        self.decide(p, "approve"); self.assertEqual(self.fake.writes, [])
        pipeline.run(); self.assertEqual(self.find("Lima")["kind"], "chow_create")

    def test_partial_scrape_stops(self):
        pipeline.run()
        for s in list(self.fake.sites)[-10:]: del self.fake.sites[s]
        with self.assertRaises(scraper.ScrapeError): pipeline.run()

    def test_decide_needs_csrf(self):
        pipeline.run(); self.assertEqual(self.web.post(f"/decide/{self.queue()[0]['key']}", data={"action": "approve"}).status_code, 403)

if __name__ == "__main__": unittest.main()
