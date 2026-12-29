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
        assert L.main(["2027-03-09", "--csv", str(out)]) == 0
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
