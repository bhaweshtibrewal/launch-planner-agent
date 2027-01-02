import csv
import datetime as dt
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "launch-planner-agent" / "scripts"))
import ladder as L  # noqa: E402


def test_product_hunt_moves_to_midweek():
    assert L.product_hunt_day(dt.date(2027, 3, 6)).weekday() == 1   # a Saturday moves to Tuesday
    assert L.product_hunt_day(dt.date(2027, 3, 10)) == dt.date(2027, 3, 10)  # a Wednesday stays


def test_product_hunt_time_converts_zone():
    rows = L.plan(dt.date(2027, 3, 9), "saas", "UTC", [])
    ph = [r for r in rows if r["place"] == "Product Hunt"][0]
    # 2027-03-09 is a Tuesday and the Hacker News day, so Product Hunt moves to Wednesday 2027-03-10
    assert ph["when"].startswith("2027-03-10T08:01") or ph["when"].startswith("2027-03-10T07:01")


def test_kind_filters_places():
    dev = {r["place"] for r in L.plan(dt.date(2027, 3, 9), "devtool", "UTC", [])}
    con = {r["place"] for r in L.plan(dt.date(2027, 3, 9), "consumer", "UTC", [])}
    assert "DevHunt" in dev and "DevHunt" not in con
    assert "Trustpilot" in con and "G2" not in con


def test_all_four_rungs_and_order():
    rows = L.plan(dt.date(2027, 3, 9), "saas", "UTC", [])
    assert {"owned", "communities", "launch-sites", "directories", "trust"} <= {r["rung"] for r in rows}
    dates = [r["date"] for r in rows]
    assert dates == sorted(dates)
    assert all(r["owner"] == "person" for r in rows)


def test_skip_and_tracking_tags():
    rows = L.plan(dt.date(2027, 3, 9), "saas", "UTC", ["Reddit"])
    assert "Reddit" not in {r["place"] for r in rows}
    hn = [r for r in rows if r["place"] == "Hacker News"][0]
    assert hn["tracking"] == "utm_source=hackernews&utm_medium=launch"


def test_main_writes_csv_and_rejects_bad_date():
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "plan.csv"
        assert L.main(["2027-03-09", "--today", "2027-01-04", "--csv", str(out)]) == 0
        assert len(list(csv.DictReader(open(out, encoding="utf-8")))) > 10
    assert L.main(["next tuesday"]) == 2


def test_hacker_news_and_product_hunt_on_different_days():
    for day in range(1, 29):
        launch = dt.date(2027, 3, day)
        rows = L.plan(launch, "saas", "UTC", [])
        hn = [r for r in rows if r["place"] == "Hacker News"][0]["date"]
        ph_day = L.product_hunt_day(launch)
        ph_day = ph_day if ph_day != launch else L.product_hunt_day(launch + dt.timedelta(days=1))
        assert hn != ph_day.isoformat()
        assert ph_day.weekday() in (1, 2, 3)
    thu = L.plan(dt.date(2027, 3, 11), "saas", "America/Los_Angeles", [])
    assert [r for r in thu if r["place"] == "Product Hunt"][0]["date"] == "2027-03-16"


def test_same_day_flag_keeps_old_behaviour():
    rows = L.plan(dt.date(2027, 3, 9), "saas", "America/Los_Angeles", [], same_day=True)
    assert [r for r in rows if r["place"] == "Product Hunt"][0]["date"] == "2027-03-09"


def test_readout_has_no_tracking_tag_and_owned_channels_come_first():
    rows = L.plan(dt.date(2027, 3, 9), "saas", "UTC", [])
    readout = [r for r in rows if r["place"] == "Readout"][0]
    assert readout["tracking"] == ""
    day0 = [r["rung"] for r in rows if r["date"] == "2027-03-09"]
    assert day0[0] == "owned"


TODAY = dt.date(2027, 3, 1)


def short(days, **kw):
    notes = []
    kind = kw.pop("kind", "saas")
    rows = L.plan(TODAY + dt.timedelta(days=days), kind, "UTC", [], today=TODAY, notes=notes, **kw)
    return rows, notes


def test_no_row_is_ever_in_the_past():
    for days in range(0, 40):
        for kind in ("saas", "devtool", "consumer", "ai"):
            for solo in (False, True):
                rows, notes = short(days, kind=kind, solo=solo)
                assert min(r["date"] for r in rows) >= TODAY.isoformat(), (days, kind)
                assert {"Launch kit", "Email list", "Product Hunt"} <= {r["place"] for r in rows}, (days, kind)
                assert any("squeezed" in n for n in notes) == (days < 21), (days, notes)


def test_squeezed_preparation_keeps_its_order():
    for days in (14, 5, 1, 0):
        rows, _ = short(days)
        day = {r["place"]: r["date"] for r in rows}
        launch = (TODAY + dt.timedelta(days=days)).isoformat()
        assert TODAY.isoformat() == day["Launch kit"] <= day["Accounts"] <= launch
    assert "BetaList" not in {r["place"] for r in short(5)[0]}


def test_solo_has_fewer_places_one_owner_and_one_public_post_a_day():
    for days in range(0, 30):
        for kind in ("saas", "devtool", "consumer", "ai"):
            solo, _ = short(days, kind=kind, solo=True)
            team, _ = short(days, kind=kind)
            assert len(solo) < len(team)
            assert {r["owner"] for r in solo} == {"you"}
            public = [r["date"] for r in solo if r["rung"] in ("communities", "launch-sites", "directories", "trust")
                      and r["place"] != "Communities"]
            assert len(public) == len(set(public)), (days, kind, public)


def test_no_budget_leaves_out_paid_places_and_says_so():
    rows, notes = short(30, no_budget=True)
    assert not [r for r in rows if r["cost"] == "paid"]
    assert any(n.startswith("Left out because they charge: BetaList") for n in notes), notes
    assert "paid" in {r["cost"] for r in short(30)[0]}


def test_a_price_is_named_only_where_the_site_says_it():
    said = {"Product Hunt", "SaaSHub", "BetaList", "App stores", "Uneed", "DevHunt", "Fazier", "G2", "Trustpilot"}
    assert set(L.COST) == said
    for kind in ("saas", "devtool", "consumer", "ai"):
        for r in short(30, kind=kind)[0]:
            if r["place"] not in said:
                assert r["cost"] == ("" if r["rung"] in ("prep", "owned", "review") else L.CHECK), r
    rows, notes = short(30, no_budget=True)
    note = next(n for n in notes if n.startswith("Price not confirmed"))
    assert "Hacker News" in note and "Product Hunt" not in note


def test_past_launch_becomes_a_follow_up():
    rows, notes = short(-5)
    assert rows and min(r["date"] for r in rows) >= TODAY.isoformat()
    assert "5 days ago" in notes[0]


def test_main_takes_days_and_refuses_both_or_neither():
    with tempfile.TemporaryDirectory() as tmp:
        md = pathlib.Path(tmp) / "plan.md"
        assert L.main(["--days", "14", "--solo", "--no-budget", "--today", "2027-03-01", "--md", str(md)]) == 0
        text = md.read_text(encoding="utf-8")
        assert "launch day 2027-03-15" in text and "| Cost | Owner |" in text and "squeezed" in text
        crew = pathlib.Path(tmp) / "launch-planner-agent.md"
        crew.write_text("launch_team: team\n", encoding="utf-8")
        assert L.main(["--days", "14", "--solo", "--today", "2027-03-01", "--md", str(md.with_name("plan-2.md")), "--profile", str(pathlib.Path(tmp) / "profile.md")]) == 0
        assert "| you |" in md.with_name("plan-2.md").read_text(encoding="utf-8")
    assert L.main([]) == 2 and L.main(["2027-03-09", "--days", "3"]) == 2 and L.main(["--days", "-1"]) == 2
    assert L.main(["2020-01-01", "--today", "2027-03-01"]) == 2


def test_a_skip_name_that_is_no_place_is_said():
    import datetime
    import importlib.util
    import pathlib
    path = pathlib.Path(__file__).resolve().parents[1] / "skills/launch-planner-agent/scripts/ladder.py"
    spec = importlib.util.spec_from_file_location("ladder_skip", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    notes = []
    rows = mod.plan(datetime.date(2027, 3, 9), "devtool", "UTC", ["HN", " hacker  news "], notes=notes)
    assert len(notes) == 1 and "'HN' is not a place in the list" in notes[0] and "Hacker News" in notes[0], notes
    assert not any(r["place"] == "Hacker News" for r in rows)
    notes = []
    mod.plan(datetime.date(2027, 3, 9), "saas", "UTC", ["DevHunt"], notes=notes)
    assert notes == []  # a real place that this kind of product does not use anyway


def test_a_plan_people_marked_is_never_written_over():
    with tempfile.TemporaryDirectory() as tmp:
        for flag, other in (("--csv", "--md"), ("--md", "--csv")):
            mine, new = pathlib.Path(tmp) / "mine", pathlib.Path(tmp) / "new"
            mine.write_text("my edited plan")
            assert L.main(["--days", "14", "--today", "2027-03-01", flag, str(mine), other, str(new)]) == 2
            assert mine.read_text() == "my edited plan" and not new.exists()
        assert L.main(["--days", "14", "--today", "2027-03-01", "--csv", str(new), "--md", str(new)]) == 2 and not new.exists()


def test_product_hunt_stays_on_launch_day_when_hacker_news_is_not_in_the_plan():
    day = dt.date(2027, 3, 9)
    for kind, skip in (("consumer", []), ("saas", ["Hacker  news"])):
        rows = L.plan(day, kind, "America/Los_Angeles", skip)
        assert "Hacker News" not in {r["place"] for r in rows}
        assert [r["date"] for r in rows if r["place"] == "Product Hunt"] == ["2027-03-09"], (kind, skip)


def test_a_folder_that_is_not_there_is_said_in_one_line():
    import contextlib
    import io
    with tempfile.TemporaryDirectory() as tmp:
        for flag in ("--md", "--csv"):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = L.main(["--days", "30", "--today", "2027-03-01", flag, str(pathlib.Path(tmp) / "no" / "plan")])
            assert code == 2 and "cannot write" in err.getvalue() and "| Date |" in out.getvalue(), err.getvalue()
