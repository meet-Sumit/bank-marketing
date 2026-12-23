"""Disposable loopback-only verification instance, independent of installed service."""
import os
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
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"sql"))
from load import load, ROOT

BIN = Path(os.environ.get("MYSQL_BIN", r"C:\Program Files\MySQL\MySQL Server 8.0\bin"))


def run():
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
                    out = ROOT/"_internal/evidence/sql"
                    load(conn, out)
                    first = {f: f.read_bytes() for f in out.glob("Q*.csv")}
                    load(conn, out)
                    assert len(first)==30 and all(f.read_bytes()==b for f,b in first.items())
                    print("Repeat load identical across 30 queries")
                    with conn.cursor() as cur:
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


if __name__ == "__main__":
    run()
