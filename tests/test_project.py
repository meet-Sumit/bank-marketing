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
    assert len(campaign["measures"]) == 17
    source = campaign["partitions"][0]["source"]["expression"]
    encoded = "".join(re.findall(r'"([A-Za-z0-9+/=]{100,})"', "".join(source)))
    embedded = zlib.decompress(base64.b64decode(encoded), -15)
    assert embedded.splitlines() == (ROOT / "data/bank_cleaned.csv").read_bytes().splitlines()
    with ZipFile(folder / "Bank_Marketing_Dashboard.pbix") as native:
        assert native.getinfo("DataModel").file_size > 0
        assert native.testzip() is None
        for part in native.namelist():
            if part.startswith("Report/definition/") and part.endswith(".json"):
                assert json.loads(native.read(part)) == json.loads((folder / ("Campaign." + part)).read_bytes())
        assert sum(f.endswith("/visual.json") for f in native.namelist()) == 40
        assert sum(f.endswith("/page.json") for f in native.namelist()) == 5
    pages = list(folder.rglob("page.json"))
    assert len(pages) == 5
    visuals = [json.loads(f.read_bytes())["visual"] for f in folder.rglob("visual.json")]
    pickers = [v for v in visuals if v["visualType"] == "slicer" and
               v["query"]["queryState"]["Values"]["projections"][0]["queryRef"] == "Limits.Value"]
    assert len(pickers) == 2
    assert len({v["syncGroup"]["groupName"] for v in pickers}) == 1
    for picker in pickers:
        assert picker["syncGroup"]["filterChanges"]
        selection = picker["objects"]["selection"][0]["properties"]
        assert selection["strictSingleSelect"]["expr"]["Literal"]["Value"] == "true"
    assert any("Campaign.Frequency share" in json.dumps(v) for v in visuals)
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


def test_offline_cube_and_economics():
    from collections import defaultdict
    from decimal import Decimal

    html = (ROOT / "reports/dashboard.html").read_text("utf8")
    rows = json.loads(html.split("const rows=")[1].split(";")[0])
    cube = defaultdict(lambda: [0, 0])
    with RAW.open() as stream:
        for row in csv.DictReader(stream, delimiter=";"):
            age = int(row["age"])
            band = "18-29" if age < 30 else "30-44" if age < 45 else "45-59" if age < 60 else "60+"
            history = row["poutcome"] if int(row["previous"]) else "no history"
            month = "jan feb mar apr may jun jul aug sep oct nov dec".split().index(row["month"]) + 1
            item = cube[row["contact"], history, month, int(row["campaign"]), band]
            item[0] += 1
            item[1] += int(row["y"] == "yes")
    assert len(rows) == len(cube)
    assert {tuple(r[:5]): r[5:] for r in rows} == dict(cube)
    for prior, expected in [(None, [733,3837.5,4253,4375.5,4018.5]),
                            (False, [3051.5,4857.5,4687,4470.5,4068]),
                            (True, [-2318.5,-1020,-434,-95,-49.5])]:
        for k in range(3, 8):
            group = [r for r in rows if r[3] > k and
                     (prior is None or (r[1] != "no history") == prior)]
            e = sum((r[3]-k)*r[5] for r in group)
            w = sum(r[6] for r in group)
            assert Decimal(e)/2 - 25*w == expected[k-3]


def test_cached_excel_calculations(metrics):
    with ZipFile(ROOT / "excel/Bank_Marketing_Analysis.xlsx") as book:
        count = 0
        for i in range(1, 9):
            sheet = ET.fromstring(book.read(f"xl/worksheets/sheet{i}.xml"))
            cells = {}
            for c in sheet.findall(".//{*}c"):
                assert c.get("t") != "e"
                if c.find("{*}f") is not None:
                    assert "#REF!" not in c.findtext("{*}f")
                    cells[c.get("r")] = float(c.findtext("{*}v"))
            count += len(cells)
            if i == 2:
                assert [cells[k] for k in ("D4","E4","F4","B7","C7","D7")] == [
                    45211,124956,5289,4355,253,21156]
            if i == 7:
                for k, values in metrics[2].items():
                    assert [cells[f"{col}{k+1}"] for col in "BCD"] == values
        assert count == 244  # Includes 24 shared formula cells
        assert len([n for n in book.namelist() if n.startswith("xl/charts/chart")]) == 2
        assert "xl/slicers/slicer1.xml" in book.namelist()


def test_visual_bindings_and_layout():
    folder = ROOT / "powerbi"
    tables = json.loads((folder / "Campaign.SemanticModel/model.bim").read_bytes())["model"]["tables"]
    names = {t["name"]: {c["name"] for c in t["columns"] + t.get("measures", [])} for t in tables}
    assert next(c for c in tables[0]["columns"] if c["name"] == "month")["sortByColumn"] == "month_num"
    for page in folder.rglob("page.json"):
        bounds = []
        for path in page.parent.rglob("visual.json"):
            v = json.loads(path.read_bytes())
            p = v["position"]
            x,y = p["x"],p["y"]
            right,bottom = x+p["width"],y+p["height"]
            assert 0 <= x < right <= 1280 and 0 <= y < bottom <= 720
            for a,b,c,d in bounds:
                assert x >= c or right <= a or y >= d or bottom <= b
            bounds.append((x,y,right,bottom))
            for role in v["visual"]["query"]["queryState"].values():
                for projection in role["projections"]:
                    entity, field = projection["queryRef"].split(".")
                    assert field in names[entity]


def test_derived_fields_and_leakage():
    import sys
    import pandas as pd
    sys.path.insert(0, str(ROOT / "python"))
    import data_preparation as prep

    assert not set(prep.PRE_CAMPAIGN) & {"y","duration","campaign","subscribed","frequency"}
    data = pd.read_csv(prep.FACT)
    prep.reconcile(data)
    data.loc[0,"month_num"] = 0
    with pytest.raises(AssertionError):
        prep.reconcile(data)
