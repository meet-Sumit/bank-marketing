"""Build the analytical file from the pinned original. Run from project root."""
import hashlib
from tempfile import NamedTemporaryFile
import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data/bank_raw.csv"
FACT = ROOT / "data/bank_cleaned.csv"
CAPS = range(3, 8)
URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
SOURCE = "https://archive.ics.uci.edu/dataset/222/bank+marketing"
FIELDS = ("age job marital education default balance housing loan contact day "
          "month duration campaign pdays previous poutcome y").split()
HASH = "d1513ec63b385506f7cfce9f2c5caa9fe99e7ba4e8c3fa264b3aaf0f849ed32d"



def acquire():
    """Restore the UCI full member only when no local original exists."""
    if CSV.exists():
        return
    response = requests.get(URL, timeout=60)
    response.raise_for_status()
    archive = response.content
    for member in ("bank.zip", "bank-full.csv"):
        with ZipFile(io.BytesIO(archive)) as package:
            if package.namelist().count(member) != 1 or package.testzip() is not None:
                raise ValueError("Unexpected or damaged archive")
            archive = package.read(member)
    raw_frame(archive)
    with NamedTemporaryFile(dir=CSV.parent, delete=False) as output:
        temp = Path(output.name)
        output.write(archive)
    try:
        temp.rename(CSV)  # Windows refuses an existing destination
    finally:
        temp.unlink(missing_ok=True)


RAW_TYPES = dict.fromkeys("age balance day duration campaign pdays previous".split(), "int64")
CLEAN_TYPES = {**RAW_TYPES, **dict.fromkeys(
    ["record_id", "subscribed", "month_num", *(f"excess_{k}" for k in CAPS)], "int64"
)}


def raw_frame(data=None):
    blob = CSV.read_bytes() if data is None else data
    if hashlib.sha256(blob).hexdigest() != HASH:
        raise ValueError("Full file hash changed. Investigate before accepting.")
    df = pd.read_csv(io.BytesIO(blob), sep=";", encoding="ascii", dtype=RAW_TYPES)
    if list(df) != FIELDS or df.shape != (45211, 17):
        raise ValueError("Unexpected source schema")
    return df


MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
DOMAINS = {
    "job": "management technician entrepreneur blue-collar unknown retired admin. services "
           "self-employed unemployed housemaid student",
    "marital": "married single divorced", "education": "primary secondary tertiary unknown",
    "contact": "telephone cellular unknown", "poutcome": "failure other success unknown",
    "month": " ".join(MONTHS), **dict.fromkeys(["default", "housing", "loan", "y"], "yes no")
}


def validate(df):
    if df[FIELDS].isna().any().any() or df.duplicated(FIELDS).any():
        raise ValueError("Missing or repeated observation. Investigate source.")
    for field in FIELDS:
        if field in DOMAINS:
            if not df[field].isin(DOMAINS[field].split()).all():
                raise ValueError(field)
        elif not pd.api.types.is_integer_dtype(df[field]):
            raise TypeError(field)
    last = df.month.map({"feb": 29, "apr": 30, "jun": 30, "sep": 30, "nov": 30}).fillna(31)
    valid = (df.age.ge(18) & df.day.between(1, last) & df.duration.ge(0)
             & df.previous.ge(0) & df.campaign.ge(1) & df.pdays.ge(-1)
             & (df.pdays.eq(-1) == df.previous.eq(0)))
    if not valid.all():
        raise ValueError("Invalid ranges or history")


def reconcile(df):
    validate(df)
    pd.testing.assert_frame_equal(df[FIELDS], raw_frame())
    if df.record_id.tolist() != list(range(1, len(df) + 1)):
        raise ValueError("Source order changed")


    pd.testing.assert_frame_equal(df, features(df.iloc[:, :18]))


# Descriptive fields only. Exclude current campaign outcomes, timing and proxies.
PRE_CAMPAIGN = ["age", "job", "marital", "education", "default", "balance",
                "housing", "loan", "pdays", "previous", "poutcome"]


def features(df):
    result = df.copy()
    for name, field, cuts, labels in [
        ("age_group", "age", [29, 44, 59], ["18-29", "30-44", "45-59", "60+"]),
        ("balance_group", "balance", [-1, 0, 999], ["negative", "zero", "1-999", "1000+"]),
        ("frequency", "campaign", [2, 5], ["1-2", "3-5", "6+"])
    ]:
        result[name] = pd.cut(df[field], [-np.inf, *cuts, np.inf], labels=labels).astype("str")
    result["subscribed"] = df.y.eq("yes").astype("int64")
    result["prior"] = np.where(df.pdays.eq(-1), "none", "prior")
    result["history"] = np.where(df.pdays.eq(-1), "no history", df.poutcome)
    home, personal = df.housing.eq("yes"), df.loan.eq("yes")
    result["loan_status"] = np.select([home & personal, home, personal],
                                      ["both", "housing", "personal"], default="neither")
    result["month_num"] = df.month.map(dict(zip(MONTHS, range(1, 13))))
    for k in CAPS:
        result[f"excess_{k}"] = (df.campaign - k).clip(lower=0)
    return result.astype(CLEAN_TYPES)



def prepare():
    acquire()
    records = raw_frame()
    validate(records)
    # Source ordinal is a reproducible row key within this specific snapshot.
    records.insert(0, "record_id", np.arange(1, len(records) + 1, dtype="int64"))
    result = features(records)
    if result.isna().any().any():
        raise ValueError("Unassigned group")
    with NamedTemporaryFile(dir=FACT.parent, delete=False) as output:
        tmp = Path(output.name)
    try:
        result.to_csv(tmp, index=False, lineterminator="\r\n")
        saved = pd.read_csv(tmp, dtype=CLEAN_TYPES)
        reconcile(saved)
        tmp.replace(FACT)
    except (ValueError, AssertionError, OSError) as exc:
        raise RuntimeError("Clean file validation failed. Previous file retained.") from exc
    finally:
        tmp.unlink(missing_ok=True)
    print(saved.groupby("frequency").agg(
        records=("record_id", "size"), attempts=("campaign", "sum"),
        subscriptions=("subscribed", "sum"), response=("subscribed", "mean")
    ))


if __name__ == "__main__":
    prepare()
