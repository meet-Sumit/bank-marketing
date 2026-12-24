"""Compare the 30 ordered SQL results with an independent raw-data baseline."""

import re
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
QUESTIONS = [f"Q{i:02}" for i in range(1, 31)]


@pytest.fixture(scope="module")
def database():
    setup = (ROOT / "sql/database_setup.sql").read_text(encoding="utf-8")
    analysis = (ROOT / "sql/business_analysis.sql").read_text(encoding="utf-8")
    parts = re.split(r"^-- (Q\d{2}) [^\n]*\n", analysis, flags=re.MULTILINE)
    assert parts[1::2] == QUESTIONS
    # Both operands in Q22 are integers, so SQLite / truncates like MySQL DIV.
    queries = {q: re.sub(r"\bDIV\b", "/", sql)
               for q, sql in zip(parts[1::2], parts[2::2], strict=True)}

    with closing(sqlite3.connect(":memory:")) as db:
        db.create_function("GREATEST", 2, max)
        db.create_function("IF", 3, lambda condition, yes, no: yes if condition else no)
        clean = pd.read_csv(ROOT / "data/bank_cleaned.csv")
        clean.to_sql("observation", db, index=False)
        db.execute("CREATE TABLE calendar_month (month_num INTEGER PRIMARY KEY, label TEXT)")
        db.executemany("INSERT INTO calendar_month VALUES (?, ?)", enumerate(MONTHS, 1))
        views = setup[setup.index("CREATE OR REPLACE VIEW outreach"):]
        db.executescript(views.replace("CREATE OR REPLACE VIEW", "CREATE VIEW"))
        yield db, queries


def ordered(frame, *keys):
    """A leading minus denotes descending order. Preserve the column order."""
    result = frame.sort_values(
        [key.lstrip("-") for key in keys],
        ascending=[not key.startswith("-") for key in keys],
    )
    return list(result.itertuples(index=False, name=None))


def exposure(frame, k):
    affected = frame[frame.campaign > k]
    return len(affected), affected.win.sum(), (affected.campaign - k).sum()


@pytest.fixture(scope="module")
def expected():
    d = pd.read_csv(ROOT / "data/bank_raw.csv", sep=";")
    d["win"] = d.y.eq("yes").astype(int)
    d["frequency"] = pd.cut(d.campaign, [0, 2, 5, float("inf")], labels=["1-2", "3-5", "6+"])
    d["age_group"] = pd.cut(d.age, [17, 29, 44, 59, float("inf")],
                            labels=["18-29", "30-44", "45-59", "60+"])
    d["balance_group"] = pd.cut(d.balance, [-float("inf"), -1, 0, 999, float("inf")],
                                labels=["negative", "zero", "1-999", "1000+"])
    d["loan_status"] = (2 * d.housing.eq("yes") + d.loan.eq("yes")).map(
        {0: "neither", 1: "personal", 2: "housing", 3: "both"}
    )
    d["prior"] = d.previous.gt(0).map({True: "prior", False: "none"})
    d["history"] = d.poutcome.where(d.previous.gt(0), "no history")
    d["age_days"] = pd.cut(d.pdays, [-1, 90, 180, float("inf")],
                           labels=["0-90", "91-180", "181+"])
    d["missing"] = d.contact.eq("unknown")
    d["high"] = d.campaign.ge(6)
    d["excess"] = (d.campaign - 5).clip(lower=0)

    def group(keys, frame=d, **metrics):
        return frame.groupby(keys, observed=True, as_index=False).agg(**metrics)

    n = ("win", "size")
    wins = ("win", "sum")
    response = ("win", "mean")
    attempts = ("campaign", "sum")
    excess = ("excess", "sum")
    calls = d.campaign.sum()
    successes = d.win.sum()
    result = {}
    result["Q01"] = [(len(d), calls, successes, len(d) - successes, d.win.mean())]
    result["Q02"] = [(d.campaign.mean(), calls / successes)]
    result["Q03"] = ordered(group("campaign", n=n, attempts=attempts), "-campaign")
    result["Q04"] = ordered(group("frequency", d[d.win == 0], attempts=attempts),
                            "-attempts", "frequency")
    work = group("frequency", attempts=attempts)
    work["share_pct"] = 100 * work.attempts / calls
    result["Q05"] = ordered(work, "-attempts", "frequency")
    result["Q06"] = ordered(group("job", wins=wins, n=n), "-wins", "job")
    result["Q07"] = ordered(group("education", n=n, response=response), "-response", "education")
    ages = group(["age_group", "frequency"], n=n)
    ages["mix"] = ages.n / ages.groupby("frequency", observed=True).n.transform("sum")
    result["Q08"] = ordered(ages, "frequency", "-n", "age_group")
    result["Q09"] = ordered(group("loan_status", d[d.balance < 0], n=n, wins=wins),
                            "-n", "loan_status")
    balances = group("balance_group", gap=response)
    balances["gap"] -= d.win.mean()
    result["Q10"] = ordered(balances, "-gap", "balance_group")
    months = group("month", n=n, response=response)
    result["Q11"] = ordered(months[months.n > months.n.mean()], "-n", "month")

    result["Q12"] = []
    for prior, cohort in d.groupby("prior", sort=True):
        previous_net = None
        for k in range(3, 8):
            count, won, extra = exposure(cohort, k)
            cost = 25 * won
            net = extra / 2 - cost
            threshold = 2 * extra / won if won else None
            change = None if previous_net is None else net - previous_net
            result["Q12"].append((prior, k, count, won, extra, cost, net, threshold, change))
            previous_net = net

    result["Q13"] = ordered(group("month", n=n, unavailable=("missing", "sum")),
                            "-unavailable", "month")
    channels = group(["frequency", "contact"], r=response, n=n)
    channels["pos"] = channels.groupby("frequency", observed=True).r.rank(
        method="dense", ascending=False
    ).astype(int)
    result["Q14"] = ordered(channels, "frequency", "pos", "contact")
    result["Q15"] = ordered(group("y", d[d.duration == 0], n=n), "y")
    result["Q16"] = ordered(group("history", n=n, wins=wins, response=response),
                            "-response", "history")
    repeat = d[d.previous > 0]
    unknown = repeat[repeat.poutcome == "unknown"]
    result["Q17"] = [(len(unknown), unknown.win.sum())]
    result["Q18"] = ordered(group("age_days", d[d.pdays >= 0], n=n, response=response),
                            "-n", "age_days")
    result["Q19"] = ordered(group("history", repeat, attempts=attempts,
                                  prior_mean=("previous", "mean")), "-attempts", "history")
    result["Q20"] = ordered(group("contact", repeat[repeat.poutcome == "success"],
                                  n=n, response=response), "-n", "contact")
    bands = group("frequency", wins=wins)
    bands["mix"] = bands.wins / successes
    result["Q21"] = ordered(bands, "frequency")
    result["Q22"] = [(d.campaign.median(),)]
    counts = group("campaign", n=n, response=response)
    result["Q23"] = ordered(counts[counts.n >= 100], "campaign")
    contacts = group("contact", excess=excess, attempts=attempts)
    contacts["portion"] = contacts.excess / contacts.pop("attempts")
    result["Q24"] = ordered(contacts, "-excess", "contact")
    result["Q25"] = ordered(group("loan_status", n=n, high_share=("high", "mean")),
                            "-high_share", "loan_status")
    result["Q26"], result["Q27"], result["Q30"] = [], [], []
    for k in range(3, 8):
        count, won, extra = exposure(d, k)
        result["Q26"].append((k, count, won, extra, extra / calls))
        # Increasing the limit by one removes one excess call per affected row.
        result["Q27"].append((k, extra, count if k < 7 else None))
        result["Q30"].append((k, count, won / count))
    result["Q28"] = ordered(group("month", excess=excess), "-excess", "month")
    result["Q29"] = ordered(group("history", d[d.campaign > 5], wins=wins, excess=excess),
                            "-wins", "history")
    return result


@pytest.mark.parametrize("question", QUESTIONS)
def test_query(question, database, expected):
    db, queries = database
    actual = db.execute(queries[question]).fetchall()
    reference = expected[question]
    assert len(actual) == len(reference)
    for index, (row, target) in enumerate(zip(actual, reference, strict=True), 1):
        assert len(row) == len(target)
        for column, (value, wanted) in enumerate(zip(row, target, strict=True), 1):
            if isinstance(wanted, float):
                wanted = pytest.approx(wanted, rel=1e-12, abs=1e-12)
            if value != wanted:
                pytest.fail(f"{question} mismatch at row {index}, column {column}")
