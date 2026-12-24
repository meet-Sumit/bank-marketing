"""Disposable loopback-only verification instance, independent of installed service."""
import os
import pytest
import numpy as np
import pandas as pd
import re
import secrets
import socket
import ssl
import subprocess
import tempfile
import time
from pathlib import Path
import pymysql
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"sql"))
from load import load, ROOT, statements, SQL

BIN = Path(os.environ.get("MYSQL_BIN", r"C:\Program Files\MySQL\MySQL Server 8.0\bin"))


def test_mysql():
    if not (BIN/"mysqld.exe").exists() or not (BIN/"mysql.exe").exists():
        pytest.skip("Set MYSQL_BIN to a MySQL 8 bin directory with mysql.exe and mysqld.exe")

    (ROOT/".cache").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT/".cache") as folder:
        base = [str(BIN/"mysqld.exe"), "--no-defaults", "--console",
                f"--basedir={BIN.parent}", f"--datadir={folder}",
                "--innodb-buffer-pool-size=64M", "--secure-file-priv=NULL",
                "--skip-log-bin", "--mysqlx=OFF"]
        init = subprocess.run(base+["--initialize"],capture_output=True)
        match = re.search(rb"root@localhost: ([^\r\n]+)",init.stderr)
        if not match or init.returncode:
            raise RuntimeError("MySQL initialization failed")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port = sock.getsockname()[1]
        proc = subprocess.Popen(base+["--bind-address=127.0.0.1",f"--port={port}"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(100):
                if proc.poll() is not None:
                    raise RuntimeError("Local server failed to start")
                try:
                    with socket.create_connection(("127.0.0.1",port),timeout=1):
                        break
                except OSError:
                    time.sleep(.25)
            key = secrets.token_hex(24)+"Ab1!"
            cli = [str(BIN/"mysql.exe"),"--no-defaults",
                   "-h127.0.0.1",f"-P{port}","-uroot","--ssl-mode=REQUIRED",
                   "--connect-expired-password"]
            def admin(pwd, sql):
                answer = subprocess.run(cli, input=sql.encode(), capture_output=True,
                                        env={**os.environ,"MYSQL_PWD":pwd,
                                             "MYSQL_TEST_LOGIN_FILE":str(Path(folder)/"none")})
                if answer.returncode:
                    raise RuntimeError("Temporary MySQL bootstrap failed, code "+
                                       str(re.findall(rb"ERROR \d+",answer.stderr)))
            admin(match[1].decode(), f"ALTER USER CURRENT_USER() IDENTIFIED BY '{key}';")
            try:
                ctx = ssl.create_default_context(cafile=str(Path(folder)/"ca.pem"))
                ctx.check_hostname = False
                with pymysql.connect(host="127.0.0.1",port=port,user="root",password=key,ssl=ctx) as conn:
                    out = Path(folder)/"results"
                    load(conn, out)
                    first = {f: f.read_bytes() for f in out.glob("Q*.csv")}
                    load(conn, out)
                    assert len(first)==30 and all(f.read_bytes()==b for f,b in first.items())
                    print("Repeat load identical across 30 queries")
                    compare_results(out)
                    with conn.cursor() as cur:
                        # Run the real Q22 against small odd, even and tied populations.
                        median = statements(SQL/"business_analysis.sql")[24]
                        assert "median_attempts" in median
                        for values in ([9,2,1], [8,2,5,1], [1,3,3,9]):
                            source = " UNION ALL ".join(
                                f"SELECT {i} record_id,{v} campaign" for i,v in enumerate(values))
                            cur.execute(median.replace("FROM outreach", f"FROM ({source}) sample_rows"))
                            assert float(cur.fetchone()[0]) == np.median(values)
                        print("Median fixtures passed")
                        cur.execute("SHOW INDEX FROM observation")
                        print(sorted({r[2] for r in cur.fetchall()}))
                        cur.execute("SELECT COUNT(*) FROM information_schema.check_constraints WHERE constraint_schema='bank_campaign'")
                        print("Checks",cur.fetchone()[0])
            finally:
                admin(key,"SHUTDOWN;")
                proc.wait(timeout=30)
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()


def compare_results(out):
    d = pd.read_csv(ROOT/"data/bank_cleaned.csv")
    d["age_days"] = pd.cut(d.pdays, [-1,90,180,99999], labels=["0-90","91-180","181+"])
    A, W, N = d.campaign.sum(), d.subscribed.sum(), len(d)
    seen = set()


    # One-based result column positions. Negative positions sort descending.
    order = {
        3: [-1], 4: [-2,1], 5: [-2,1], 6: [-2,1], 7: [-3,1], 8: [2,-3,1],
        9: [-2,1], 10: [-2,1], 11: [-2,1], 12: [1,2], 13: [-3,1], 14: [1,5,2],
        16: [-4,1], 18: [-2,1], 19: [-2,1], 20: [-2,1], 24: [-2,1],
        25: [-3,1], 28: [-2,1], 29: [-2,1]
    }


    def check(i, rows):
        actual = pd.read_csv(out / f"Q{i:02}.csv")
        expected = pd.DataFrame(rows, columns=actual.columns)
        by = order.get(i, [1])
        expected = expected.sort_values([expected.columns[abs(k)-1] for k in by],
                                        ascending=[k > 0 for k in by], ignore_index=True)
        # Never reorder the actual output. Catch unstable tie breaks and wrong denominators.
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False,
                                      atol=1e-9, rtol=0, obj=f"Q{i:02}")
        seen.add(i)


    def group(i, key, fn, data=d, accept=lambda g: True):
        items = []
        for k,g in data.groupby(key, observed=True):
            if accept(g):
                items.append([*(k if isinstance(k,tuple) else (k,)), *fn(g)])
        check(i,items)


    def rate(g):
        return g.subscribed.mean()


    def wins(g):
        return g.subscribed.sum()


    def volume(g):
        return g.campaign.sum()


    def extra(g):
        return (g.campaign-5).clip(lower=0).sum()


    check(1, [[N,A,W,N-W,W/N]])
    check(2, [[A/N,A/W]])
    group(3,"campaign",lambda g:[len(g),volume(g)])
    group(4,"frequency",lambda g:[volume(g)],d[d.y=="no"])
    group(5,"frequency",lambda g:[volume(g),100*volume(g)/A])
    group(6,"job",lambda g:[wins(g),len(g)])
    group(7,"education",lambda g:[len(g),rate(g)])
    group(8,["age_group","frequency"],lambda g:[len(g),len(g)/(d.frequency==g.frequency.iloc[0]).sum()])
    group(9,"loan_status",lambda g:[len(g),wins(g)],d[d.balance<0])
    group(10,"balance_group",lambda g:[rate(g)-W/N])
    group(11,"month",lambda g:[len(g),rate(g)],accept=lambda g:len(g)>N/12)
    seg, caps, steps, responses = [], [], [], []
    for prior,part in [("all",d), ("none",d[d.previous==0]), ("prior",d[d.previous>0])]:
        last = None
        for k in range(3,8):
            g = part[part.campaign>k]
            e = volume(g)-k*len(g)
            w = wins(g)
            net = e/2-25*w
            if prior=="all":
                caps.append([k,len(g),w,e,e/A])
                steps.append([k,e,len(g) if k<7 else np.nan])
                responses.append([k,len(g),rate(g)])
            else:
                seg.append([prior,k,len(g),w,e,25*w,net,2*e/w,net-last if last is not None else np.nan])
            last = net
    check(12,seg)
    group(13,"month",lambda g:[len(g),(g.contact=="unknown").sum()])
    rank = d.groupby(["frequency","contact"]).subscribed.agg(["mean","size"])
    rank["pos"] = rank.groupby(level=0)["mean"].rank(method="dense",ascending=False)
    check(14,rank.reset_index().values.tolist())
    group(15,"y",lambda g:[len(g)],d[d.duration==0])
    group(16,"history",lambda g:[len(g),wins(g),rate(g)])
    u=d[(d.previous>0)&(d.poutcome=="unknown")]
    check(17,[[len(u),wins(u)]])
    group(18,"age_days",lambda g:[len(g),rate(g)])
    group(19,"history",lambda g:[volume(g),g.previous.mean()],d[d.previous>0])
    group(20,"contact",lambda g:[len(g),rate(g)],d[d.history=="success"])
    group(21,"frequency",lambda g:[wins(g),wins(g)/W])
    check(22,[[d.campaign.median()]])
    group(23,"campaign",lambda g:[len(g),rate(g)],accept=lambda g:len(g)>=100)
    group(24,"contact",lambda g:[extra(g),extra(g)/volume(g)])
    group(25,"loan_status",lambda g:[len(g),(g.campaign>5).mean()])
    check(26,caps)
    check(27,steps)
    group(28,"month",lambda g:[extra(g)])
    group(29,"history",lambda g:[wins(g),extra(g)],d[d.campaign>5])
    check(30,responses)
    assert seen==set(range(1,31))
    print("Python matched all 30 result sets")
