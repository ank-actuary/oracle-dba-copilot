# oracle-dba-copilot

An AI agent playbook for **Oracle DBAs on Linux**: it SSHes to the database host as the `oracle` user, runs vetted read-only SQL through `sqlplus`, interprets the results, and proposes a fix — it never changes anything without approval.

> `data/snapshot.sample.json` is **sample data**; no real database is referenced.

## Architecture
```mermaid
flowchart LR
  U[DBA] --> A[AI agent]
  A --> G[Command guardrails]
  G --> S[ssh as oracle<br/>key auth, optional jump host]
  S --> Q[sqlplus / as sysdba]
  Q --> D[(Oracle DB)]
  Q -->|rows| P[dba.py analysis]
  P --> A --> U
```

## Triage workflow
```mermaid
flowchart TD
  start([User: DB is slow]) --> w[Top wait classes]
  w -->|User I/O| io[Top SQL by reads + storage latency]
  w -->|Concurrency / locks| bl[Blocking tree]
  w -->|Commit| lg[Redo log size & switch rate]
  bl --> kill{Approve kill session?}
  kill -->|yes| k[ALTER SYSTEM KILL SESSION]
  kill -->|no| rpt[Report only]
  io --> rpt
  lg --> rpt
```

## Sample waits (seconds)
```mermaid
pie showData
  title Wait time by class (sample)
  "User I/O" : 5210
  "Commit" : 940
  "Concurrency" : 310
```

## Run the demo
```bash
uv run src/dba.py --demo
```
```
DB ORCLPRD (sample)
 - tablespace DATA01 92.3% full
 - FRA 86.4% full - check archivelog deletion policy
 - 1 blocked session(s); root blocker SID 412 (184s)
 - top wait class: User I/O (5210s)
```

## Checks included (`sql/`)
tablespace usage · wait classes · FRA usage · blocking sessions. Add more as plain `.sql` files; the agent runs only files in this folder.
