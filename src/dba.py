"""Run health SQL on an Oracle host (ssh -> sqlplus) or analyse a sample snapshot.

  uv run src/dba.py --demo
  uv run src/dba.py --host db01 --sql sql/tablespace.sql   (needs ssh key + sqlplus)
"""
import argparse, json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
LIMITS = {"tablespace_used_pct": 85, "fra_used_pct": 80, "blocked_sessions": 0}

def run_sql(host: str, sql_file: Path) -> str:
    script = "set pagesize 200 linesize 200\n" + sql_file.read_text() + "\nexit\n"
    cmd = ["ssh", host, "sqlplus -s / as sysdba"]
    return subprocess.run(cmd, input=script, capture_output=True, text=True).stdout

def analyse(s: dict) -> list[str]:
    out = [f"tablespace {t['name']} {t['used_pct']}% full" for t in s["tablespaces"] if t["used_pct"] > LIMITS["tablespace_used_pct"]]
    if s["fra_used_pct"] > LIMITS["fra_used_pct"]: out.append(f"FRA {s['fra_used_pct']}% full - check archivelog deletion policy")
    if len(s["blocking"]) > LIMITS["blocked_sessions"]:
        b = s["blocking"][0]; out.append(f"{len(s['blocking'])} blocked session(s); root blocker SID {b['blocker']} ({b['seconds']}s)")
    top = max(s["waits"], key=lambda w: w["seconds"]); out.append(f"top wait class: {top['wait_class']} ({top['seconds']}s)")
    return out

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--demo", action="store_true")
    a.add_argument("--host"); a.add_argument("--sql", type=Path); x = a.parse_args()
    if x.demo:
        snap = json.loads((ROOT / "data" / "snapshot.sample.json").read_text())
        print(f"DB {snap['db']}"); [print(" -", f) for f in analyse(snap)]
    else:
        print(run_sql(x.host, x.sql))
