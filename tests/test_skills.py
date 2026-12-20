import csv
import datetime as dt
import json
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

from _load import EXAMPLE, FIX, load

scout = load("raise-scout", "scout.py")
market = load("raise-market", "market.py")
model = load("raise-model", "model.py")
plan = load("raise-plan", "plan.py")
deck = load("raise-deck", "deck.py")
investors = load("raise-investors", "investors.py")
outreach = load("raise-outreach", "outreach.py")
coach = load("raise-coach", "coach.py")
terms = load("raise-terms", "terms.py")
dataroom = load("raise-dataroom", "dataroom.py")
updates = load("raise-updates", "update.py")


def fixture(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as f:
        return json.load(f)


def quiet(fn, *a):
    with redirect_stdout(StringIO()) as out:
        fn(*a)
    return out.getvalue()


class Workdir(unittest.TestCase):
    """Each test gets a copy of the sample raise/ folder."""
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = os.path.join(self.tmp, "raise")
        shutil.copytree(EXAMPLE, self.dir)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def read(self, name):
        with open(os.path.join(self.dir, name), encoding="utf-8") as f:
            return f.read()


class ScoutTest(unittest.TestCase):
    def test_search_sorted_by_ratings(self):
        apps = scout.parse_search(fixture("apple-search.json"))
        self.assertEqual([a["name"] for a in apps], ["Big App", "Small App"])
        self.assertEqual(apps[0]["rating"], 4.62)

    def test_reviews_feed(self):
        data = fixture("apple-reviews-page1.json")
        r = scout.parse_reviews(data)
        self.assertEqual(len(r), 3)
        self.assertEqual(scout.app_name_from_feed(data), "Big App")

    def test_themes(self):
        self.assertIn("fees and pricing", scout.themes_for("The fees are crazy"))
        self.assertIn("bugs and crashes", scout.themes_for("It crashes every morning"))
        self.assertEqual(scout.themes_for("Lovely colours"), [])

    def test_needs_five_mentions(self):
        res = scout.analyze_reviews(scout.parse_reviews(fixture("apple-reviews-page1.json")))
        self.assertEqual(res["low_reviews"], 2)
        self.assertIsNone(res["weak_point"])

    def test_weak_point_with_evidence(self):
        reviews = [{"rating": 1, "text": "too expensive, the fee doubled"} for _ in range(6)] + [{"rating": 5, "text": "fine"}]
        res = scout.analyze_reviews(reviews)
        self.assertEqual(res["weak_point"], "fees and pricing")
        self.assertEqual(res["evidence"], "6 of 6 recent 1-2 star reviews mention fees and pricing")

    def test_urls(self):
        self.assertIn("term=inventory+app", scout.search_url("inventory app", "ng"))
        self.assertIn("/ng/rss/customerreviews/page=2/id=99/", scout.reviews_url("99", "ng", 2))


class MarketTest(unittest.TestCase):
    def test_sizes_and_assumptions(self):
        with open(os.path.join(EXAMPLE, "market-inputs.json")) as f:
            res = market.size(json.load(f))
        self.assertEqual(res["bottom_up"]["tam"], 2500000 * 96)
        self.assertAlmostEqual(res["bottom_up"]["som"], 2500000 * 96 * 0.3 * 0.04)
        self.assertEqual(len(res["assumptions"]), 7)

    def test_flags_missing_source_and_bad_share(self):
        res = market.size({"bottom_up": {"customers": {"value": 100}, "sam_share": {"value": 30, "source": "x"},
                                         "price_per_year": {"value": 10, "source": "x"}, "som_share": {"value": 0.1, "source": "x"}}})
        self.assertTrue(any("no source" in p for p in res["problems"]))
        self.assertTrue(any("fraction" in p for p in res["problems"]))

    def test_flags_disagreement(self):
        res = market.size({"top_down": {"category_spend": {"value": 1e9, "source": "a"}, "sam_share": {"value": 0.5, "source": "a"}, "som_share": {"value": 0.5, "source": "a"}},
                           "bottom_up": {"customers": {"value": 1000, "source": "a"}, "sam_share": {"value": 0.5, "source": "a"},
                                         "price_per_year": {"value": 10, "source": "a"}, "som_share": {"value": 0.5, "source": "a"}}})
        self.assertTrue(any("differ" in p for p in res["problems"]))


class ModelTest(unittest.TestCase):
    def base(self, **kw):
        a = {"price_per_month": 10, "new_customers_month1": 100, "churn_monthly": 0.05, "cac": 20, "cogs_pct": 0.2,
             "growth_rate": 0.0, "other_costs_monthly": 0, "months": 12}
        a.update(kw)
        return a

    def test_steady_state_math(self):
        m = model.run(self.base())
        first = m["months"][0]
        self.assertEqual(first["customers"], 100)
        self.assertEqual(first["revenue"], 1000)
        self.assertEqual(first["marketing"], 2000)
        s = m["summary"]
        self.assertEqual(s["ltv"], 160.0)        # 10 * 0.8 / 0.05
        self.assertEqual(s["ltv_to_cac"], 8.0)
        self.assertEqual(s["payback_months"], 2.5)

    def test_runs_out_of_cash_warning(self):
        m = model.run(self.base(team=[{"role": "x", "salary": 50000}], start_cash=10000))
        self.assertEqual(m["summary"]["runs_out_of_cash_month"], 1)
        self.assertTrue(any("runs out" in w for w in m["summary"]["warnings"]))

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            model.run({"price_per_month": 10})
        with self.assertRaises(ValueError):
            model.run(self.base(churn_monthly=1.5))

    def test_example(self):
        with open(os.path.join(EXAMPLE, "assumptions.json")) as f:
            s = model.run(json.load(f))["summary"]
        self.assertEqual(s["break_even_month"], 16)
        self.assertIsNone(s["runs_out_of_cash_month"])


class PlanDeckTest(Workdir):
    def test_skeleton_then_check(self):
        os.remove(os.path.join(self.dir, "plan.md"))
        text = plan.skeleton(self.dir)
        self.assertIn("## Financials and the ask", text)
        self.assertIn("Raising: $400K", text)
        with open(os.path.join(self.dir, "plan.md"), "w") as f:
            f.write(text)
        problems = plan.check(self.dir)
        self.assertTrue(any("gaps" in p for p in problems))

    def test_example_plan_passes(self):
        self.assertEqual(plan.check(self.dir), [])

    def test_changed_number_is_caught(self):
        p = os.path.join(self.dir, "plan.md")
        with open(p) as f:
            t = f.read().replace("$400K", "$500K")
        with open(p, "w") as f:
            f.write(t)
        self.assertTrue(any("raise" in x for x in plan.check(self.dir)))

    def test_deck_escapes_and_counts(self):
        doc, left = deck.build({"startup": "A<b>", "slides": [{"title": "<script>x</script>", "points": ["EDIT: me"]}, {"title": "Two"}]})
        self.assertNotIn("<script>x", doc)
        self.assertIn("&lt;script&gt;", doc)
        self.assertIn("1 / 2", doc)
        self.assertEqual(left, ["<script>x</script>"])

    def test_deck_draft_has_ten_slides(self):
        d = deck.draft(self.dir)
        self.assertEqual([s["title"] for s in d["slides"]][1:], deck.ORDER[1:])


class InvestorsTest(Workdir):
    TODAY = dt.date(2026, 12, 20)

    def test_validate_rejects_bad_rows(self):
        rows = investors.read_deals(os.path.join(self.dir, "deals.csv"))
        good, bad = investors.validate(rows, self.TODAY, 12)
        reasons = " | ".join(b["reason"] for b in bad)
        self.assertIn("older than 12 months", reasons)
        self.assertIn("no source link", reasons)
        self.assertEqual(len(good), 6)

    def test_future_and_bad_dates(self):
        rows = [{"investor": "A", "date": "2027-05-01", "source_url": "https://a.example/x"},
                {"investor": "B", "date": "last spring", "source_url": "https://a.example/y"}]
        good, bad = investors.validate(rows, self.TODAY, 12)
        self.assertEqual(good, [])
        self.assertIn("future", bad[0]["reason"])
        self.assertIn("unreadable", bad[1]["reason"])

    def test_dedupe_and_name_matching(self):
        d = dt.date(2026, 10, 1)
        rows = [{"investor": "Sample Ventures", "startup": "X", "_date": d}, {"investor": "Sample Ventures LLC", "startup": "X", "_date": d}]
        self.assertEqual(len(investors.dedupe(rows)), 1)
        self.assertEqual(investors.norm_name("The Sample Capital Partners"), "sample")

    def test_rank_prefers_fit(self):
        rows = investors.read_deals(os.path.join(self.dir, "deals.csv"))
        good, _ = investors.validate(rows, self.TODAY, 12)
        with open(os.path.join(self.dir, "config.json")) as f:
            ranked = investors.rank(investors.dedupe(good), json.load(f), self.TODAY)
        names = [r["investor"] for r in ranked]
        self.assertEqual(names[-1], "Sample Northlight Fund")   # US series A: weakest fit
        self.assertIn("https://example.com/news/sample-shopline", ranked[names.index("Sample Harbor Ventures")]["evidence"])

    def test_cli_writes_csv(self):
        class A: pass
        a = A(); a.dir = self.dir; a.today = "2026-12-20"; a.months = 12; a.verify_links = False
        quiet(investors.cmd_check, a)
        with open(os.path.join(self.dir, "investors.csv"), newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["rank"], "1")

    def test_sec_parse(self):
        rows = investors.parse_sec(fixture("sec-search.json"))
        self.assertEqual(rows[0]["fund"], "Sample Seed Fund I, L.P.")
        self.assertEqual(rows[0]["filed"], "2026-11-15")
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[0]["link"].startswith("https://www.sec.gov/Archives/edgar/data/1234567/"))

    def test_sec_needs_identity(self):
        class A: pass
        a = A(); a.dir = self.dir; a.keywords = ""; a.months = 12
        old = os.environ.pop("SEC_USER_AGENT", None)
        try:
            with self.assertRaises(SystemExit):
                investors.cmd_sec(a)
        finally:
            if old:
                os.environ["SEC_USER_AGENT"] = old


class OutreachTest(Workdir):
    def args(self, **kw):
        class A: pass
        a = A(); a.dir = self.dir
        for k, v in kw.items():
            setattr(a, k, v)
        return a

    def test_needs_founder_name(self):
        cfgp = os.path.join(self.dir, "config.json")
        with open(cfgp) as f:
            cfg = json.load(f)
        del cfg["founder_name"]
        with open(cfgp, "w") as f:
            json.dump(cfg, f)
        with self.assertRaises(SystemExit):
            outreach.cmd_draft(self.args(top=5, cap=20))

    def test_email_has_name_hook_and_opt_out(self):
        with open(os.path.join(self.dir, "config.json")) as f:
            cfg = json.load(f)
        t = outreach.email_text({"investor": "Sample Harbor Ventures"}, cfg, "Saw your pre-seed in Shopline.")
        self.assertIn("Ada Okafor", t)
        self.assertIn("Saw your pre-seed", t)
        self.assertIn("reply \"no\"", t)
        self.assertIn("$400K", t)

    def test_no_is_final(self):
        quiet(outreach.cmd_log, self.args(investor="X", event="no", date="2026-12-01", note=None))
        with self.assertRaises(SystemExit):
            outreach.cmd_log(self.args(investor="X", event="sent", date="2026-12-02", note=None))

    def test_followups_day_3_and_7_then_stop(self):
        quiet(outreach.cmd_log, self.args(investor="Y", event="sent", date="2026-12-01", note=None))
        self.assertIn("Follow up 1", quiet(outreach.cmd_followups, self.args(today="2026-12-04")))
        self.assertNotIn("for Y:", quiet(outreach.cmd_followups, self.args(today="2026-12-02")))
        quiet(outreach.cmd_log, self.args(investor="Y", event="sent", date="2026-12-04", note=None))
        self.assertIn("Follow up 2", quiet(outreach.cmd_followups, self.args(today="2026-12-08")))
        quiet(outreach.cmd_log, self.args(investor="Y", event="sent", date="2026-12-08", note=None))
        self.assertNotIn("for Y:", quiet(outreach.cmd_followups, self.args(today="2026-12-30")))

    def test_invite_is_utc_ics(self):
        quiet(outreach.cmd_invite, self.args(investor="Z Fund", start="2027-01-07T10:00+01:00", minutes=30))
        with open(os.path.join(self.dir, "outreach", "z-fund-invite.ics")) as f:
            ics = f.read()
        self.assertIn("DTSTART:20270107T090000Z", ics)
        self.assertIn("DTEND:20270107T093000Z", ics)
        self.assertIn("SUMMARY:Kiosko x Z Fund", ics)


class CoachTermsRoomUpdatesTest(Workdir):
    def test_coach_uses_data(self):
        text, n = coach.build(self.dir, "Sample Harbor Ventures")
        self.assertIn("Why are we a fit for you?", text)
        self.assertIn("market inputs have no source", text)
        self.assertIn("ShelfCount", text)
        self.assertGreater(n, 10)

    def test_terms_simple_round(self):
        res = terms.priced_round(4000000, 1000000, {"holders": {"F": 1000000}})
        rows = {r["holder"]: r["after"] for r in res["table"]}
        self.assertAlmostEqual(rows["New investors"], 0.2, places=4)
        self.assertAlmostEqual(rows["F"], 0.8, places=4)

    def test_terms_pool_target(self):
        res = terms.priced_round(4000000, 1000000, {"holders": {"F": 1000000}, "pool": 0}, pool_target=0.1)
        rows = {r["holder"]: r["after"] for r in res["table"]}
        self.assertAlmostEqual(rows["Option pool"], 0.1, places=3)
        self.assertAlmostEqual(rows["New investors"], 0.2, places=3)
        self.assertAlmostEqual(sum(rows.values()), 1.0, places=3)

    def test_terms_scan(self):
        found = {f["clause"] for f in terms.scan(self.read("term-sheet.txt"))}
        self.assertIn("Exclusivity or no-shop", found)
        self.assertNotIn("Participating preferred", found)   # it says non-participating
        tough = {f["clause"] for f in terms.scan("2x liquidation preference, fully participating, full ratchet anti-dilution")}
        self.assertTrue({"Participating preferred", "Full ratchet anti-dilution", "Liquidation preference above 1x"} <= tough)

    def test_dataroom(self):
        base = os.path.join(self.dir, "dataroom")
        have, missing = dataroom.check(base, "pre-seed")
        self.assertEqual(have, [])
        os.makedirs(os.path.join(base, "03-pitch"), exist_ok=True)
        open(os.path.join(base, "03-pitch", "kiosko-deck.pdf"), "w").close()
        have, missing = dataroom.check(base, "pre-seed")
        self.assertEqual([h[1] for h in have], ["Pitch deck"])

    def test_update(self):
        with open(os.path.join(self.dir, "metrics.json")) as f:
            text, month = updates.draft(json.load(f), None, "Kiosko")
        self.assertEqual(month, "2026-11")
        self.assertIn("Revenue: $960 (+26% vs last month)", text)
        self.assertIn("Runway: 8 months", text)
        self.assertIn("Intros to FMCG distributors", text)


if __name__ == "__main__":
    unittest.main()
