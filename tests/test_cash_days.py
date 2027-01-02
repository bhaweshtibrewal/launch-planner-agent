"""Tests for cash_days.py. Balances are checked by a second way: a purse that is walked from day to day."""
import calendar
import contextlib
import datetime as dt
import io
import pathlib
import random
import re
import shlex
import subprocess
import sys
import tempfile
from fractions import Fraction as F

ROOT = pathlib.Path(__file__).resolve().parents[1]
P = next(ROOT.glob("**/scripts/cash_days.py"), ROOT / "skills/launch-planner-agent/scripts/cash_days.py")
sys.path.insert(0, str(P.parent))
import cash_days as cd  # noqa: E402

D = dt.date
PLAN = """start: 2027-03-01
start money: 10000
credit line: 3000
running cost: 3100
reserve: 1000
2027-03-12, Factory second half, -6000, sure, after: Test result
2027-03-21, Test result, event
2027-04-01, Orders, +5000, hoped
2027-04-10, Refund, +500, sure
"""


def call(*args, text=PLAN, name="w12.txt"):
    with tempfile.TemporaryDirectory() as tmp:
        f = pathlib.Path(tmp, name)
        f.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cd.main([str(f), *args])
        return code, out.getvalue(), err.getvalue()


def run(*args, **kw):
    code, out, err = call(*args, **kw)
    assert code == 0, err
    return out


def refused(text, *words, args=()):
    code, out, err = call(*args, text=text)
    assert code == 2 and not out and err.count("\n") == 1 and "Traceback" not in err, (code, out, err)
    for w in words:
        assert w in err, (w, err)


def row(out, start):
    return next((l for l in out.splitlines() if l.startswith(start)), "no row " + start + "\n" + out)


def purse(money, running, moves, start, end):
    """The second way: a purse on every single day. A day's running cost is gone the next morning."""
    day, left, seen = start, F(money), []
    while True:
        left += sum((F(a) for d, a in moves if d == day), F(0))
        seen.append((day, left))
        if day == end:
            return seen
        left -= F(running) / calendar.monthrange(day.year, day.month)[1]
        day += dt.timedelta(1)


def test_balance_on_each_day_that_moves():
    out = run()
    # 1 to 12 March: 11 days at 100 = 1,100. 10,000 - 1,100 - 6,000 = 2,900
    assert re.search(r"-6,000\.00 +2,900\.00", row(out, "Fri 12 Mar 2027")), out
    # 1 April: a whole March = 3,100. 10,000 - 3,100 - 6,000 + 5,000 = 5,900, without the orders 900
    assert re.search(r"\+5,000\.00 +5,900\.00 +900\.00", row(out, "Thu 1 Apr 2027")), out
    # 10 April: 9 days of April at 103.33 = 930. 5,900 - 930 + 500 = 5,470
    assert re.search(r"\+500\.00 +5,470\.00 +470\.00", row(out, "Sat 10 Apr 2027")), out


def test_worst_day_with_and_without_the_credit_line_and_hoped_money():
    out = run()
    # the eve of the orders: 10,000 - 30 x 100 - 6,000 = 1,000 on 31 March. The reserve of 1,000 is just kept
    assert re.search(r"Wed 31 Mar 2027 +1,000\.00 +4,000\.00 +enough", row(out, "All money as written")), out
    # without the orders it goes on: 9 April: 10,000 - 3,100 - 8 x 103.33 - 6,000 = 73.33
    line = row(out, "Without hoped money")
    assert re.search(r"Fri 9 Apr 2027 +73\.33 +3,073\.33 +UNDER YOUR RESERVE from 1 Apr", line), out


def test_words_for_credit_line_and_not_enough():
    out = run(text=PLAN.replace("start money: 10000", "start money: 8000"))
    # 8,000 - 3,000 - 6,000 = -1,000 on 31 March. Zero on 21 March, so the first day below is 22 March
    assert re.search(r"-1,000\.00 +2,000\.00 +ON THE CREDIT LINE from 22 Mar", row(out, "All money")), out
    out = run(text=PLAN.replace("start money: 10000", "start money: 6000"))
    # 6,000 - 1,100 - 6,000 = -1,100 on 12 March, -3,000 on 31 March: the line is just enough. Without the orders: -3,926.67
    assert "ON THE CREDIT LINE from 12 Mar" in row(out, "All money")
    assert re.search(r"-926\.67 +NOT ENOUGH from 1 Apr 2027, 926\.67 short", row(out, "Without hoped")), out
    out = run(text=PLAN.replace("credit line: 3000", "credit line: 0").replace("start money: 10000", "start money: 8000"))
    assert "NOT ENOUGH from 22 Mar 2027, 1,000.00 short" in row(out, "All money") and "with the credit line" not in out, out


def test_paid_before_you_know():
    out = run()
    assert "You pay 6,000.00 for Factory second half on Fri 12 Mar 2027, 9 days before you know: Test result (Sun 21 Mar 2027)." in out, out
    out = run("--move", "Factory second half=+10")
    assert "before you know" not in out and "Nothing is paid before the thing it hangs on" in out, out
    out = run("--move", "Factory second half=+9")
    assert "on the same day as Test result" in out, out
    out = run("--move", "Factory second half=+8")
    assert "1 day before you know" in out, out


def test_paid_out_of_money_that_is_not_there_yet_and_money_that_comes_too_early():
    out = run(text=PLAN.replace("after: Test result", "after: orders"))
    assert "20 days before the money is there: Orders" in out, out
    out = run(text=PLAN.replace("+5000, hoped", "+5000, hoped, after: Shop opens") + "2027-04-05, Shop opens, event\n")
    assert "Orders (+5,000.00) stands on Thu 1 Apr 2027, 4 days before the thing it hangs on: Shop opens" in out, out


def test_a_payment_that_hangs_on_something_without_a_day():
    out = run(text=PLAN.replace("2027-03-21, Test result", "?, Test result"))
    assert "You pay 6,000.00 for Factory second half on Fri 12 Mar 2027 and it is not known when Test result comes." in out, out
    assert "Nothing is paid before" not in out
    assert "when Samples comes" in run(text=PLAN.replace("after: Test result", "after: Samples"))
    assert "No line says what it hangs on" in run(text=PLAN.replace(", after: Test result", ""))


def test_what_if_drop_move_hoped():
    out = run("--drop", "factory SECOND half")
    # without the 6,000 the worst day is 31 March with 7,000
    assert re.search(r"As written.*1,000\.00", out) and re.search(r"Changed, all money +Wed 31 Mar 2027 +7,000\.00", out), out
    out = run("--hoped", "50")
    # 2,500 of 5,000 on 1 April: 10,000 - 3,100 - 6,000 + 2,500 = 3,400
    assert re.search(r"\+2,500\.00 +5,900\.00 +3,400\.00", row(out, "Thu 1 Apr 2027")), out
    out = run("--move", "Orders=+14")
    # 9 April without orders: 73.33. 10 to 14 April with the 500: 10,000 - 3,100 - 13 x 103.33 - 6,000 + 500 = 56.67
    assert re.search(r"Changed, all money +Wed 14 Apr 2027 +56\.67", out), out
    assert run("--move", "Orders=2027-04-15").split("\n", 3)[3] == out.split("\n", 3)[3]
    out = run("--drop", "Test result")
    assert "Test result" in out.split("Not given")[1], out


def test_200_random_plans_agree_with_the_purse():
    rnd = random.Random(12)
    for _ in range(200):
        start = D(2027, rnd.randint(1, 12), rnd.randint(1, 28))
        money, running = rnd.randint(0, 20000), rnd.choice([0, 0, 900, 3100, 777])
        credit, share = rnd.choice([0, 2000]), rnd.choice([100, 50, 33, 0])
        lines, text = [], f"start: {start}\nmoney: {money}\ncredit line: {credit}\nrunning cost: {running}\nreserve: 500\n"
        for i in range(rnd.randint(1, 12)):
            d, a, hoped = start + dt.timedelta(rnd.randint(0, 120)), rnd.randint(-900000, 500000), rnd.random() < 0.6
            hoped = hoped and a > 0
            lines.append((d, F(a, 100), hoped))
            text += f"{d}, Thing {i}, {a / 100:+.2f}, {'hoped' if hoped else 'sure'}\n"
        plan = cd.parse([("t", text)])
        end = max(d for d, _, _ in lines)
        for part in (F(share, 100), F(0)):
            seen = purse(money, running, [(d, a * part if h else a) for d, a, h in lines], start, end)
            s = cd.scan(plan, part, end)
            low = min(v for _, v in seen)
            assert s["left"] == low and s["day"] == next(d for d, v in seen if v == low), text
            for name, limit in (("zero", 0), ("reserve", 500), ("credit", -credit)):
                assert s[name] == next((d for d, v in seen if v < limit), None), (name, text)
            for d, v in seen:
                assert cd.balance(plan, d, part) == v, (d, text)


def test_running_cost_over_months_of_different_length_and_a_leap_year():
    for start in (D(2027, 1, 31), D(2028, 2, 28), D(2027, 12, 15)):
        plan = cd.parse([("t", f"start: {start}\nmoney: 0\nrunning cost: 1000\n{start}, Go, event\n")])
        for n in (0, 1, 2, 28, 29, 31, 60, 365, 400):
            end = start + dt.timedelta(n)
            assert cd.balance(plan, end, F(1)) == purse(0, 1000, [], start, end)[-1][1], (start, n)
    assert cd.running(cd.parse([("t", "start: 2027-01-01\nmoney: 0\nrunning cost: 1000\n2027-01-01, Go, event\n")]), D(2028, 1, 1)) == 12000


def test_the_sum_by_hand_adds_up():
    line = next(l for l in run().splitlines() if l.startswith("By hand"))
    n = [F(x.replace(",", "")) for x in re.findall(r"-?[\d,]+\.\d\d", line)]
    assert n[0] + n[1] - n[2] - n[3] == n[4] == 1000, line


def test_the_order_inside_one_day():
    out = run(text=PLAN + "2027-04-10, Duty, -5400, sure\n")
    # 10 April: 970 at night is fine. If the duty goes out before the 500 comes: 5,900 - 930 - 5,400 = -430
    assert re.search(r"-4,900\.00 +70\.00", row(out, "Sat 10 Apr 2027")) and "-430.00" in out and "same day" in out, out


def test_free_to_promise():
    # without the orders 73.33 on the worst day: under the reserve, so nothing is free
    assert "Free to promise" not in run()
    # with 4,000 more: 4,073.33 - 1,000 = 3,073.33
    assert "3,073.33" in next(l for l in run(text=PLAN.replace("money: 10000", "money: 14000")).splitlines() if l.startswith("Free to promise"))


def test_what_is_missing_is_named_and_never_guessed():
    out = run(text="start: 2027-03-01\nmoney: 500\n2027-03-05, Sign, ?\n?, Duty, -100\n2027-03-09, Orders, +50\n2027-03-10, Card print, -20, after: Logo\n")
    said = out.split("Not given")[1]
    for w in ("Sign", "Duty", "running cost", "credit line", "reserve", "day of Logo"):
        assert w in said, (w, out)
    assert "Counted as hoped" in out and "Orders" in out.split("Counted as hoped")[1], out
    assert "<=530.00" in out and "at most" in out, out
    # the duty has no day: 480 - 100 = 380 if it falls before the worst day
    assert "380.00" in out, out


def test_an_open_sum_that_is_hoped_for_is_no_cost():
    out = run(text=PLAN + "2027-04-09, Prize, ?, hoped, after: Refund\n")
    assert "<=" not in out and "You pay for" not in out and "sum of Prize" in out and "Prize stands on" in out, out


def test_a_column_called_hoped_is_not_read_the_wrong_way_round():
    out = run(text="start: 2027-03-01\nmoney: 5\nday,what,out,in,hoped\n2027-03-03,Sales,,900,yes\n")
    assert "Counted as hoped" in out and 'column "hoped"' in out.split("Not used")[1], out


def test_no_start_money_says_what_is_needed():
    out = run(text=PLAN.replace("start money: 10000\n", ""))
    # worst with all money: -9,000, with the reserve of 1,000 kept: 10,000. Without the orders -9,926.67: 10,926.67
    assert "start money" in out.split("Not given")[1] and "10,000.00" in out and "10,926.67" in out, out
    assert "NOT ENOUGH" not in out and "enough" not in out, out


def test_before_the_start_and_after_the_end_is_not_counted_but_named():
    out = run(text=PLAN + "2027-02-20, Photos, -900, sure\nuntil: 2027-04-05\n")
    assert "Photos" in out.split("Before the start day")[1] and "Refund" in out.split("After the last day")[1], out
    assert "2,900.00" in out and "Sat 10 Apr" not in out


def test_ways_to_write_a_day():
    start = D(2027, 3, 1)
    for t in ("2027-03-22", "22 March 2027", "22 Mar", "Mon 22 March", "Monday, 22 March 2027", "March 22, 2027", "Mar 22nd", "22.3.2027", "22/03/2027", "03/22/2027", "+21"):
        assert cd.day_of(t, "x", start, []) == D(2027, 3, 22), t
    assert cd.day_of("10 January", "x", D(2027, 11, 20), []) == D(2028, 1, 10)
    assert cd.day_of("20 June", "x", D(2027, 6, 28), []) == D(2027, 6, 20)
    assert cd.day_of("?", "x", start, []) is None
    doubts = []
    assert cd.day_of("Tue 22 March 2027", "x", start, doubts) == D(2027, 3, 22) and "is a Monday" in doubts[0]
    for bad in ("03/04/2027", "31 June 2027", "2027-02-30", "soon", "18-31 March", "22", "March", "week 3"):
        try:
            cd.day_of(bad, "line 4", start, [])
        except cd.InputError as e:
            assert "line 4" in str(e), e
        else:
            raise AssertionError(bad)


def test_ways_to_write_a_sum():
    a = lambda t: cd.amount(t, "x", set())
    assert a("-4000") == a("- 4,000.00") == a(chr(0x2212) + "4 000") == a("-€4.000,00") == a("€ -4000") == a("out 4000") == a("-4000 EUR") == -4000
    assert a("+3000") == a("in 3000") == a("+ R$ 3.000,00") == 3000 and a("event") == a("0") == 0 and a("?") is None and a("") is None
    for bad in ("4000", "-4,000", "-4k", "-4000 per week", "-10%", "--4", "-4000 each", "-ten", "-1e5", "(4000)", "-3-4", "out -4000"):
        try:
            a(bad)
        except cd.InputError as e:
            assert "x" in str(e)
        else:
            raise AssertionError(bad)


def test_two_currencies_are_not_added():
    refused(PLAN.replace("-6000", "-6000 USD").replace("+500,", "+500 EUR,"), "one currency", "EUR", "USD")
    assert "4,900" not in run(text=PLAN.replace("-6000", "-€6000").replace("+500,", "+500 EUR,"))


def test_thousands_commas_do_not_cut_a_sum():
    assert "-6,000.00" in run(text=PLAN.replace("-6000", "-6,000.00"))
    refused(PLAN.replace("-6000", "-6,000"), "line 6", "two ways", "6000")
    refused(PLAN.replace(", -6000, sure, after: Test result", ",-6,000,sure").replace("2027-03-12, ", "2027-03-12,"), "line 6")


def test_table_with_semicolons_and_two_files():
    with tempfile.TemporaryDirectory() as tmp:
        a, b = pathlib.Path(tmp, "a.csv"), pathlib.Path(tmp, "b.txt")
        a.write_bytes("﻿Day;What;Out;In;Sure;After\n12.3.2027;\"Factory; second half\";6.000,00;;;Test result\n21.3.2027;Test result;event;;;\n"
                      "1.4.2027;Orders;;5000;no;\n10.4.2027;Refund;0;500;yes;\n;;;;;\n;Total;6000;5500;;\n".encode("utf-8"))
        b.write_text("start: 1 March 2027\nbank today: 10 000\ncredit: 3000\nrunning costs: 3100 a month\nreserve: 1000\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert cd.main([str(a), str(b)]) == 0
        same = lambda t: re.findall(r"-?[\d,]+\.\d\d", t.replace(";", ""))
        assert same(out.getvalue()) == same(run()) and "Total" in out.getvalue().split("Not used")[1], out.getvalue()


def test_it_fails_with_one_sentence():
    refused("", "start")
    refused("start: 2027-03-01\n", "no line")
    refused(PLAN.replace("start: 2027-03-01\n", ""), "start")
    refused(PLAN.replace("start: 2027-03-01", "start: 1 March"), "year")
    refused(PLAN + "we also need a party\n", "line 10")
    refused(PLAN + "2027-03-03, Party, 900\n", "line 10", "-900", "+900")
    refused(PLAN + "2027-03-03, Rent, phone, -900\n", "line 10")
    refused(PLAN + "2027-03-03, Party, -900, perhaps not\n", "line 10", "perhaps not")
    refused(PLAN + "2037-03-03, Party, -900\n", "line 10", "years")
    refused(PLAN + "reserve: 5\n", "reserve", "twice")
    refused(PLAN.replace("3100", "3100 a week"), "running cost", "month")
    refused(PLAN.replace("credit line: 3000", "credit line: -3000"), "credit line")
    refused("start: 2027-03-01\nday,what,out,in\n2027-03-03,Party,900,900\n", "line 3")
    refused("start: 2027-03-01\nday,what,out,in\n2027-03-03,Party,-900,\n", "line 3")
    refused("start: 2027-03-01\nday,what,out,in\n2027-03-03,,900,\n", "line 3", "name")
    refused("start: 2027-03-01\nday,what,out,in\n2027-03-03,Hall, big,900,,\n", "line 3", "big")
    refused("start: 2027-03-01\nday,what,out,in\n2027-03-03,Hall,900,,5\n", "line 3", "quotes")
    refused(PLAN, "Party", "Orders", args=("--drop", "Party"))
    refused(PLAN, "--move", args=("--move", "Orders"))
    refused(PLAN, "--move", "+14", args=("--move", "Orders=14"))
    refused(PLAN, "before the start", args=("--move", "Orders=-60"))
    refused(PLAN, "--hoped", args=("--hoped", "120"))
    refused(PLAN + "2027-04-20, Test result, event\n", "Test result", "two")
    refused(b"PK\x03\x04 a spreadsheet", "CSV")
    said = io.StringIO()
    with contextlib.redirect_stderr(said):
        assert cd.main(["/no/such/w12.csv"]) == 2 and cd.main([str(ROOT)]) == 2 and cd.main([]) == 2
    assert "Traceback" not in said.getvalue()


def test_never_more_than_35_lines():
    long = " with a rather long name that goes on and on for quite a while"
    many = "".join(f"{D(2027, 3, 2) + dt.timedelta(i)}, Thing {i}{long}, {'-' if i % 3 else '+'}{100 + i}, {'hoped' if i % 6 == 0 else ''}, after: Thing {i + 9}{long}\n"
                   for i in range(120)).replace(", ,", ",")
    nasty = "".join(f"?, Open {i}{long}, -5\n2027-03-04, Dark {i}{long}, ?\n2027-02-0{i + 1}, Early {i}{long}, -5\n2027-12-0{i + 1}, Late {i}{long}, -5\nTue 3 March 2027, Odd {i}{long}, +5\n"
                    for i in range(9)) + "until: 2027-11-01\n"
    for text in (PLAN, PLAN + many, PLAN + many + nasty, "start: 2027-03-01\n" + many + nasty):
        for args in ((), ("--hoped", "50"), ("--drop", "Thing 4" + long, "--move", f"Thing 5{long}=+20", "--drop", "Thing 6" + long) if many in text else ()):
            out = run(*args, text=text)
            assert len(out.splitlines()) <= 35, (len(out.splitlines()), out)
            assert max(map(len, out.splitlines())) <= 150, out
    assert "more days" in out and len(run("--full", text=PLAN + many).splitlines()) > 120


def test_the_worst_day_stays_in_a_short_table():
    many = "".join(f"{D(2027, 4, 11) + dt.timedelta(i)}, Thing {i}, +300, sure\n" for i in range(60))
    out = run(text=PLAN + many)
    assert row(out, "Wed 31 Mar 2027").endswith("<- worst day") and "more days" in out, out


def test_a_name_that_stands_twice_moves_together():
    out = run("--drop", "Rent", text=PLAN + "2027-03-02, Rent, -700\n2027-04-02, Rent, -700\n")
    assert "Rent (2 lines)" in out and re.search(r"Changed, all money +Wed 31 Mar 2027 +1,000\.00", out), out


def test_it_reads_only_and_uses_no_network():
    src = P.read_text(encoding="utf-8")
    assert not re.search(r"import (socket|urllib|http|subprocess)|write_text|\"w\"|date\.today|\.now\(", src)


def test_work_grows_with_the_plan_and_not_faster():
    """Counts the sums, no clock: ten times the lines, not much more than ten times the work."""
    def steps(n):
        text = PLAN + "".join(f"{D(2027, 3, 2) + dt.timedelta(i % 200)}, Thing {i}, -1, after: Test result\n" for i in range(n))
        count = [0]

        def trace(frame, event, arg):
            count[0] += 1
            return trace
        plan = cd.parse([("t", text)])
        sys.settrace(trace)
        try:
            cd.render(plan)
        finally:
            sys.settrace(None)
        return count[0]
    assert steps(2000) < 25 * steps(200)


def test_examples_and_the_run_in_the_readme():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    shown = re.findall(r"```console\n\$ python3 \S*cash_days\.py ([^\n]+)\n(.*?)```", readme, re.S)
    assert shown, "no run of cash_days.py in the README"
    for args, want in shown:
        r = subprocess.run([sys.executable, "-I", "-B", str(P), *shlex.split(args)], cwd=ROOT / "examples", capture_output=True, text=True)
        assert r.returncode == 0 and r.stdout.strip() == want.strip(), r.stdout + r.stderr
    for f in ("cash-days.csv", "cash-days.txt"):
        r = subprocess.run([sys.executable, "-I", "-B", str(P), str(ROOT / "examples" / f)], capture_output=True, text=True)
        assert r.returncode == 0 and "WORST DAY" in r.stdout, r.stdout + r.stderr


def test_a_short_word_for_thousands_or_for_a_week_is_no_currency():
    for bad in ("-2 mio", "-3 cr", "-5 lac", "-18 tsd", "-2bn", "-900/mo", "-900/wk", "-900 pw", "-5 L"):
        refused(PLAN.replace("-6000", bad), "line 6", "plain sum")
    for bad in ("15000/yr", "15000 pa", "15000 p.a.", "300 pw", "300/wk"):
        refused(PLAN.replace("3100", bad), "running cost")
    for good in ("3100/mo", "3100 pm", "3100 p.m.", "3100 / month", "EUR 3100 a month"):
        assert run(text=PLAN.replace("3100", good)) == run(), good
    for good in ("-6000 kr", "-6000 CHF", "-L 6000", "-B/.6000"):
        assert "-6,000.00" in run(text=PLAN.replace("-6000", good)), good


def test_a_number_sign_in_a_name_does_not_cut_off_the_sum():
    for name in ("Invoice # 12", "Order #  4471"):
        for text in (PLAN + f"2027-03-20, {name}, -900, sure\n", PLAN + f"March 20, 2027, {name}, -900\n", PLAN + f"2027-03-20; {name}; -900\n"):
            out = run(text=text)
            assert "-900.00" in row(out, "Sat 20 Mar 2027") and "sum of" not in out, out
    table = "start: 2027-03-01\nmoney: 5000\nday,what,out,in\n"
    for line in ("2027-03-20,Invoice # 12,900,", '2027-03-20,"Invoice # 12",900,', "2027-03-20,Invoice,900, # paid, by card"):
        assert "4,100.00" in row(run(text=table + line + "\n"), "Sat 20 Mar 2027"), line
    for note in ("# by card", "# by card, maybe", "# was, -800", "#"):
        assert run(text=PLAN.replace("after: Test result", "after: Test result " + note)) == run(), note
    assert run(text=PLAN.replace("10000", "10000 # bank, -3 fees")) == run()


def test_a_day_without_a_year_is_not_taken_from_last_year():
    start, said = D(2027, 3, 1), []
    assert cd.day_of("2 October", "x", start, said) == D(2027, 10, 2) and "no year" in said[0]
    assert cd.day_of("20 December", "x", start, []) == D(2026, 12, 20)
    assert cd.day_of("29 February", "x", start, []) == D(2028, 2, 29)
    out = run(text=PLAN + "2 October, Tax, -9000, sure\n")
    assert "-9,000.00" in row(out, "Sat 2 Oct 2027") and "Before the start day" not in out, out
    assert "Thu 15 Apr 2027" in run(text=PLAN + "until: 15 April\n") and "15 Oct 2027" in run(text=PLAN + "until: 15 October\n")
