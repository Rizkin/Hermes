#!/usr/bin/env python3
"""Export test matrix on synthetic.db -> temp dir. No vault, no live data."""
import datetime
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

W = os.path.expanduser("~/shadow-work")
CLI = f"{W}/build/bin/shadow-vault-export"
DB = f"{W}/fixtures/synthetic.db"
NOW = "2026-10-20T12:00:00+00:00"
tmp = tempfile.mkdtemp()
OUT = f"{tmp}/Shadow_work"
KN = f"{tmp}/knowledge"
os.makedirs(KN + "/reviews")
open(f"{KN}/project_context.md", "w").write("# Project context\nZQXCANARY status body\n")
open(f"{KN}/project_context.backup-20261015-0930.md", "w").write("old ZQXCANARY status\n")
open(f"{KN}/reviews/20261016-0100-review.md", "w").write("---\ntrigger: volume\nmodel: anthropic/claude-opus-5.5\n---\nZQXCANARY what changed\n")
open(f"{tmp}/exclude.txt", "w").write("20261019_200000_5ee5ee\n")
results = []


def run(db=DB, extra=(), now=NOW):
    p = subprocess.run([sys.executable, CLI, "--db", db, "--knowledge", KN, "--out", OUT, "--exclude-file", f"{tmp}/exclude.txt", "--now", now, *extra],
                       capture_output=True, text=True)
    return p.returncode, (json.loads(p.stdout) if p.stdout.strip().startswith("{") else p.stdout + p.stderr)


def check(name, cond, detail=""):
    results.append(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


def tree():
    return sorted(os.path.relpath(os.path.join(d, f), OUT) for d, _, fs in os.walk(OUT) for f in fs)


def snap():
    return {p: open(os.path.join(OUT, p), "rb").read() for p in tree()}


rc, s1 = run()
t = tree()
check("first run writes notes", rc == 0 and s1["written"] > 0, f"{s1}")
check("expected sessions only (telegram, discord, cli, delete-target) = 4", s1["sessions"] == 4, f"sessions={s1['sessions']}")
check("cron/excluded/active sessions absent", not any(k in x for k in ("5ee5ee", "ffffff", "acace1") for x in t))
check("tree has Index, Status(+History), Reviews, Days, Sessions", all(any(x.startswith(p) for x in t) for p in
      ("_Index.md", "Status/Current status.md", "Status/History/", "Reviews/", "Days/", "Sessions/")), str(len(t)) + " files")
rc, s2 = run()
check("second run = 0 writes (idempotent)", s2["written"] == 0 and s2["deleted"] == 0, f"{s2}")
# transcript fidelity
voice = [x for x in t if "a1b2c3" in x][0]
txt = open(f"{OUT}/{voice}", encoding="utf-8").read()
check("voice turns marked, quotes stripped", "(voice)" in txt and "I am feeling okay." in txt and '"I am feeling okay."' not in txt)
check("tool rows + compaction summary excluded", '{"x": 1}' not in txt and "MUST NOT APPEAR" not in txt)
check("no system/tool JSON", "tool_calls" not in txt)
# frontmatter parses (simple YAML subset) for all notes
bad = []
for x in t:
    body = open(f"{OUT}/{x}", encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", body, re.S)
    if not m:
        bad.append(x)
        continue
    for line in m.group(1).splitlines():
        if not re.match(r"^[A-Za-z0-9_]+: .+", line):
            bad.append(f"{x}: {line}")
check("every note has valid frontmatter lines", not bad, str(bad[:3]))
# Windows-safe names + LF + no BOM
check("filenames Windows-safe", not any(re.search(r'[<>:"|?*]', x) for x in t))
raw = open(f"{OUT}/{[x for x in t if '090909' in x][0]}", "rb").read()
check("LF only, UTF-8, no BOM, non-ASCII preserved", b"\r\n" not in raw and not raw.startswith(b"\xef\xbb\xbf") and "café".encode() in raw)

# every [[wiki link]] must resolve to a real note
broken = []
for x in tree():
    for tgt in re.findall(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", open(f"{OUT}/{x}", encoding="utf-8").read()):
        if not os.path.exists(os.path.join(os.path.dirname(OUT), tgt + ".md")):
            broken.append((x, tgt))
check("all wiki links resolve to existing notes", not broken, str(broken[:3]))
# continued session -> only its note (+ day + index) change
before = snap()
c = sqlite3.connect(DB)
c.execute("insert into messages (session_id, role, content, timestamp, _compressed_summary, active, compacted) values ('20261019_093000_d4e5f6','user','ZQXCANARY continued',1792000000,0,1,0)")
c.execute("update sessions set last_activity_at=1792000000 where id='20261019_093000_d4e5f6'")
c.commit()
rc, s3 = run()
after = snap()
changed = sorted(p for p in after if before.get(p) != after[p])
check("continued session rewrites only its note + day + index", {"d4e5f6" in p or p.startswith("Days/") or p == "_Index.md" for p in changed} <= {True} and len(changed) <= 3, str(changed))
c.execute("delete from messages where content='ZQXCANARY continued'")
c.execute("update sessions set last_activity_at=(select max(timestamp) from messages where session_id='20261019_093000_d4e5f6') where id='20261019_093000_d4e5f6'")
c.commit()
c.close()
# deletion: copy db, delete session
db2 = f"{tmp}/copy.db"
shutil.copy(DB, db2)
c = sqlite3.connect(db2)
before_files = tree()
rc, s4 = run(db=db2)  # the copy equals the original -> deadbe present
c.execute("delete from messages where session_id='20261017_080000_deadbe'")
c.execute("delete from sessions where id='20261017_080000_deadbe'")
c.commit()
c.close()
dead_before = [p for p in tree() if "deadbe" in p]
rc, s5 = run(db=db2)
check("session present before delete", len(dead_before) == 1, str(dead_before))
check("deleted session's note removed, day note updated", s5["deleted"] >= 1 and not [p for p in tree() if "deadbe" in p], str(s5))
check("empty day folder/day note pruned or updated", not os.path.exists(f"{OUT}/Days/2026-10-17.md") or "delete me" not in open(f"{OUT}/Days/2026-10-17.md").read())
# safety: empty db must not wipe
empty = f"{tmp}/empty.db"
c = sqlite3.connect(empty)
for (sql,) in sqlite3.connect(f"file:{DB}?mode=ro", uri=True).execute("select sql from sqlite_master where type='table' and name in ('sessions','messages','session_model_usage')"):
    c.execute(sql)
c.commit()
c.close()
n_before = len(tree())
rc, s6 = run(db=empty)
check("empty source never wipes existing notes", s6["deleted"] == 0 and len(tree()) >= n_before - 0, str(s6))
# out must be named Shadow_work
p = subprocess.run([sys.executable, CLI, "--db", DB, "--knowledge", KN, "--out", f"{tmp}/other"], capture_output=True, text=True)
check("refuses --out not named Shadow_work", p.returncode != 0)
# writes nothing outside OUT
outside = [os.path.join(d, f) for d, _, fs in os.walk(tmp) for f in fs if not os.path.join(d, f).startswith((OUT, KN)) and not f.endswith((".db", ".txt"))]
check("nothing written outside --out", not outside, str(outside))
# dry run
shutil.rmtree(OUT)
rc, s7 = run(extra=["--dry-run"])
check("--dry-run writes nothing", s7["written"] > 0 and not os.path.exists(OUT))
shutil.rmtree(tmp)
print("ALL PASS" if all(results) else f"{results.count(False)} FAILED")
sys.exit(0 if all(results) else 1)
