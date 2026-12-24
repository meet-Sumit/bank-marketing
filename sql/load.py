"""Load only the dedicated local project schema. DDL separate from data transaction."""
import re
import pandas as pd
import pymysql
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from data_preparation import ROOT, FACT, MONTHS, reconcile, CLEAN_TYPES

SQL = ROOT / "sql"


def statements(path):
    source = re.sub(r"(?m)^--.*$", "", path.read_text(encoding="utf8"))
    return [q.strip() for q in source.split(";") if q.strip()]


def load(conn, output=None):
    df = pd.read_csv(FACT, dtype=CLEAN_TYPES)
    reconcile(df)

    with conn.cursor() as cur:
        for stmt in statements(SQL/"database_setup.sql"):
            cur.execute(stmt)
        use_db, quality, totals_sql, *queries = statements(SQL/"business_analysis.sql")
        cur.execute(use_db)
        conn.begin()
        try:
            cur.executemany("INSERT INTO calendar_month VALUES (%s,%s) AS incoming "
                            "ON DUPLICATE KEY UPDATE label=incoming.label", list(enumerate(MONTHS, 1)))
            data = df.drop(columns="month")
            names = ",".join(f"`{name}`" for name in data)
            values = ",".join(["%s"] * len(data.columns))
            updates = ",".join(f"`{k}`=incoming.`{k}`" for k in data.columns[1:])
            query = f"INSERT INTO observation ({names}) VALUES ({values}) AS incoming ON DUPLICATE KEY UPDATE {updates}"
            for offset in range(0, len(data), 1000):
                cur.executemany(query, list(data.iloc[offset:offset+1000].itertuples(index=False,name=None)))
            cur.execute(quality)
            if cur.fetchone()[0]:
                raise ValueError("Domain check failed")
            cur.execute(totals_sql)
            totals = cur.fetchone()
            if totals != (len(df),len(df),int(df.campaign.sum()),int(df.subscribed.sum()),int(df.excess_5.sum())):
                raise ValueError("Totals mismatch")
            conn.commit()
            print("MySQL", conn.get_server_info(), list(map(int,totals)))
        except Exception:
            conn.rollback()
            raise
        if len(queries) != 30:
            raise ValueError("Expected 30 business questions")
        for number, stmt in enumerate(queries, 1):
            cur.execute(stmt)
            result = pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
            if result.empty:
                raise ValueError(f"Q{number:02} returned no rows")
            print(f"Q{number:02}", len(result), "rows")
            if output is not None:
                output.mkdir(parents=True, exist_ok=True)
                dest = output / f"Q{number:02}.csv"
                tmp = dest.with_suffix(".tmp")
                result.to_csv(tmp, index=False, lineterminator="\n")
                tmp.replace(dest)


if __name__ == "__main__":
    from getpass import getpass
    with pymysql.connect(host="127.0.0.1", user=input("Local project user: "),
                         password=getpass("Password: ")) as connection:
        load(connection)
