"""Offline checks for the distributed campaign snapshot."""
import base64
import csv
import zlib
import hashlib
from itertools import zip_longest
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pytest

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/bank_raw.csv"


def test_original_bytes():
    assert hashlib.sha256(RAW.read_bytes()).hexdigest() == (
        "d1513ec63b385506f7cfce9f2c5caa9fe99e7ba4e8c3fa264b3aaf0f849ed32d"
    )


@pytest.fixture(scope="module")
def metrics():
    bands = {name: [0, 0] for name in ("1-2", "3-5", "6+")}
    limits = {k: [0, 0, 0] for k in range(3, 8)}
    with RAW.open(newline="") as source, (ROOT / "data/bank_cleaned.csv").open(newline="") as saved:
        original = csv.DictReader(source, delimiter=";")
        cleaned = csv.DictReader(saved)
        assert len(original.fieldnames) == 17 and len(cleaned.fieldnames) == 31
        for index, (row, fact) in enumerate(zip_longest(original, cleaned), 1):
            assert row and fact and int(fact["record_id"]) == index
            assert all(fact[key] == value for key, value in row.items())
            attempts = int(row["campaign"])
            win = int(row["y"] == "yes")
            band = "1-2" if attempts <= 2 else "3-5" if attempts <= 5 else "6+"
            assert fact["frequency"] == band and int(fact["subscribed"]) == win
            bands[band][0] += attempts
            bands[band][1] += win
            for k, values in limits.items():
                assert int(fact[f"excess_{k}"]) == max(0, attempts-k)
                if attempts > k:
                    values[0] += 1
                    values[1] += win
                    values[2] += attempts-k
    return index, bands, limits


def test_campaign_totals(metrics):
    count, bands, _ = metrics
    assert count == 45211
    assert bands == {"1-2": [42554, 3962], "3-5": [39471, 1074], "6+": [42931, 253]}
    assert list(map(sum, zip(*bands.values()))) == [124956, 5289]


def test_limits(metrics):
    limits = metrics[2]
    assert list(limits.values()) == [[9641,709,36916], [6119,392,27275], [4355,253,21156],
                                     [3064,161,16801], [2329,114,13737]]
    for k in range(3, 7):
        assert limits[k][2] - limits[k+1][2] == limits[k][0]


def test_sql_questions():
    sql = (ROOT / "sql/business_analysis.sql").read_text("utf8")
    assert re.findall(r"^-- Q(\d+)", sql, re.M) == [f"{i:02}" for i in range(1, 31)]


def test_notebook_outputs():
    notebook = json.loads((ROOT / "python/exploratory_analysis.ipynb").read_bytes())
    cells = [c for c in notebook["cells"] if c["cell_type"] == "code"]
    assert [c["execution_count"] for c in cells] == list(range(1, 11))
    assert all(o["output_type"] != "error" for c in cells for o in c["outputs"])


def test_powerbi_structure():
    folder = ROOT / "powerbi"
    for f in folder.rglob("*"):
        if f.suffix in {".json", ".pbip", ".pbir", ".pbism", ".bim"}:
            json.loads(f.read_bytes())
    model = json.loads((folder / "Campaign.SemanticModel/model.bim").read_bytes())["model"]
    campaign = next(t for t in model["tables"] if t["name"] == "Campaign")
    assert len(campaign["measures"]) == 14
    source = campaign["partitions"][0]["source"]["expression"]
    encoded = "".join(re.findall(r'"([A-Za-z0-9+/=]{100,})"', "".join(source)))
    embedded = zlib.decompress(base64.b64decode(encoded), -15)
    assert embedded.splitlines() == (ROOT / "data/bank_cleaned.csv").read_bytes().splitlines()
    pages = list(folder.rglob("page.json"))
    assert len(pages) == 5
    assert all(len(list(p.parent.rglob("visual.json"))) == 8 for p in pages)


def test_office_packages():
    with ZipFile(ROOT / "excel/Bank_Marketing_Analysis.xlsx") as book:
        xml = book.read("xl/workbook.xml")
        assert b"absPath" not in xml
        assert len(ET.fromstring(xml).findall(".//{*}sheet")) == 9
    with ZipFile(ROOT / "reports/Campaign_Review.pptx") as deck:
        slides = [name for name in deck.namelist() if re.fullmatch(r"ppt/slides/slide\d+.xml", name)]
        assert len(slides) == 6
        assert all(ET.fromstring(deck.read(name)).findall(".//{*}t") for name in slides)


def test_report_links():
    for doc in [ROOT / "README.md", ROOT / "reports/Business_Insights.md",
                ROOT / "interview/Interview_Guide.md"]:
        for url in re.findall(r"\]\(([^)]+)\)", doc.read_text("utf8")):
            if not url.startswith("https://"):
                assert (doc.parent / url).is_file(), url
    assert (ROOT / "reports/Briefing.pdf").read_bytes().rstrip().endswith(b"%%EOF")
