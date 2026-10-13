#!/usr/bin/env python3
"""Build synthetic state.db fixtures with the REAL schema (copied from the snapshot). All fake content has ZQXCANARY.

Outputs (under ~/shadow-work/fixtures/):
  scenarios/<name>.db + scenarios.json   gate scenarios with expected decisions
  synthetic.db                           export scenarios (telegram voice, discord, cli desk, cron, delete-target, active)
"""
import datetime
import json
import os
import sqlite3

W = os.path.expanduser("~/shadow-work")
SNAP = f"{W}/fixtures/state.snapshot.db"
OUT = f"{W}/fixtures"
NOW = datetime.datetime(2026, 10, 20, 12, 0, tzinfo=datetime.timezone.utc)
LAST_REVIEW = NOW - datetime.timedelta(days=3)


def schema():
    src = sqlite3.connect(f"file:{SNAP}?mode=ro", uri=True)
    return [r[0] for r in src.execute("select sql from sqlite_master where type='table' and name in ('sessions','messages','session_model_usage')")]


def new_db(path):
    if os.path.exists(path):
        os.remove(path)
    db = sqlite3.connect(path)
    for sql in schema():
        db.execute(sql)
    return db


def add_session(db, sid, source="telegram", start=None, title="ZQXCANARY session", model="deepseek/deepseek-v4.1-flash",
                session_key=None):
    start = start or (NOW - datetime.timedelta(days=1))
    db.execute("insert into sessions (id, source, created_source, session_key, title, model, started_at, last_activity_at, message_count) "
               "values (?,?,?,?,?,?,?,?,0)",
               (sid, source, source, session_key or f"agent:main:{source}:dm:1", title, model, start.timestamp(), start.timestamp()))


def add_msgs(db, sid, start, turns, user_text="ZQXCANARY user line", asst_text="ZQXCANARY assistant line", gap_s=60):
    t = start.timestamp()
    last = t
    for i in range(turns):
        for role, txt in (("user", f"{user_text} {i}"), ("assistant", f"{asst_text} {i}")):
            db.execute("insert into messages (session_id, role, content, timestamp, _compressed_summary, active, compacted) values (?,?,?,?,0,1,0)",
                       (sid, role, txt, t))
            last = t
            t += gap_s
    db.execute("update sessions set last_activity_at=?, message_count=message_count+? where id=?", (last, turns * 2, sid))
    return last


def gate_scenario(name, turns, cron_turns=0, huge=False, last_user_age_min=600, flag_turns=None, state=None, flag=False,
                  trigger_cmd=None, expect=None, expect_state_changed=None, note=""):
    path = f"{OUT}/scenarios/{name}.db"
    db = new_db(path)
    end = NOW - datetime.timedelta(minutes=last_user_age_min)
    if turns:
        add_session(db, f"2026{name}_aaaaaa", start=end - datetime.timedelta(minutes=turns * 2 + 5))
        if huge:  # 20 turns but ~1.2M chars of assistant text -> >300K tokens
            add_msgs(db, f"2026{name}_aaaaaa", end - datetime.timedelta(minutes=turns * 2 + 5), turns,
                     asst_text="ZQXCANARY " + "x" * 60_000)
        else:
            add_msgs(db, f"2026{name}_aaaaaa", end - datetime.timedelta(minutes=turns * 2 + 5), turns)
    if cron_turns:
        add_session(db, f"cron_{name}_bbbbbb", source="cron", session_key="agent:cron:job1",
                    start=end - datetime.timedelta(minutes=cron_turns * 2 + 5))
        add_msgs(db, f"cron_{name}_bbbbbb", end - datetime.timedelta(minutes=cron_turns * 2 + 5), cron_turns)
    db.commit()
    db.close()
    st = {"last_review_at": LAST_REVIEW.isoformat(), "last_run_at": None, "runs_this_month": 0, "month": "2026-10"}
    st.update(state or {})
    return {"name": name, "db": path, "state": st, "flag": flag, "trigger_cmd": trigger_cmd, "expect": expect,
            "expect_state_changed": expect_state_changed, "note": note}


def build_gate():
    os.makedirs(f"{OUT}/scenarios", exist_ok=True)
    two_h = (NOW - datetime.timedelta(hours=2)).isoformat()
    sc = [
        gate_scenario("quiet", 5, expect="skip", note="5 turns, nothing flagged"),
        gate_scenario("t149", 149, expect="skip", note="one under the turn threshold"),
        gate_scenario("t150", 150, expect="trigger", expect_state_changed=True, trigger_cmd="true", note="exactly at threshold"),
        gate_scenario("tok300k", 20, huge=True, expect="trigger", expect_state_changed=True, trigger_cmd="true", note="token volume only"),
        gate_scenario("recent10", 200, last_user_age_min=10, expect="skip", note="user spoke 10 min ago"),
        gate_scenario("flag9", 9, flag=True, expect="skip", note="flag but only 9 turns"),
        gate_scenario("flag12", 12, flag=True, expect="trigger", expect_state_changed=True, trigger_cmd="true", note="flag + 12 turns"),
        gate_scenario("runs4", 200, state={"runs_this_month": 4}, expect="skip", note="monthly cap"),
        gate_scenario("rollover", 200, state={"runs_this_month": 4, "month": "2026-09"}, expect="trigger", expect_state_changed=True,
                      trigger_cmd="true", note="month rollover resets counter (expects runs_this_month==1 after)"),
        gate_scenario("spacing", 200, state={"last_run_at": two_h}, expect="skip", note="2 h after last run"),
        gate_scenario("cron_only", 0, cron_turns=300, expect="skip", note="volume is all cron sessions"),
        gate_scenario("t150_cmdfail", 150, flag=True, trigger_cmd="false", expect="trigger", expect_state_changed=False,
                      note="trigger-cmd fails -> state and flag unchanged"),
    ]
    json.dump({"now": NOW.isoformat(), "scenarios": sc}, open(f"{OUT}/scenarios/scenarios.json", "w"), indent=1)
    return sc


def build_export():
    path = f"{OUT}/synthetic.db"
    db = new_db(path)
    d = lambda days, h=10, m=0: datetime.datetime(2026, 10, 20 - days, h, m, tzinfo=datetime.timezone.utc)
    # telegram voice + typed
    add_session(db, "20261018_043000_a1b2c3", "telegram", d(2, 4, 30), title='ZQXCANARY "voice" session: Zaeem')
    t = d(2, 4, 30).timestamp()
    for role, txt in (("user", "Start"), ("assistant", "Okay, ZQXCANARY opening."), ("user", '"I am feeling okay."'),
                      ("assistant", "ZQXCANARY reply two."), ("user", '"Red."'), ("assistant", "Dropped. ZQXCANARY")):
        db.execute("insert into messages (session_id, role, content, timestamp, _compressed_summary, active, compacted) values (?,?,?,?,0,1,0)",
                   ("20261018_043000_a1b2c3", role, txt, t))
        t += 90
    db.execute("insert into messages (session_id, role, content, timestamp) values (?,?,?,?)", ("20261018_043000_a1b2c3", "tool", '{"x": 1}', t))
    db.execute("insert into messages (session_id, role, content, timestamp, _compressed_summary) values (?,?,?,?,1)", ("20261018_043000_a1b2c3", "assistant", "ZQXCANARY SUMMARY MUST NOT APPEAR", t))
    db.execute("update sessions set last_activity_at=? where id=?", (t, "20261018_043000_a1b2c3"))
    # discord
    add_session(db, "20261019_093000_d4e5f6", "discord", d(1, 9, 30), title="ZQXCANARY discord walk", session_key="agent:main:discord:dm:2")
    add_msgs(db, "20261019_093000_d4e5f6", d(1, 9, 30), 4)
    # cli desk, title with illegal filename chars and unicode
    add_session(db, "20261019_140000_090909", "cli", d(1, 14, 0), title='ZQXCANARY desk: draft <2000> "chars"? | a/b', model="deepseek/deepseek-v4-pro")
    add_msgs(db, "20261019_140000_090909", d(1, 14, 0), 3, user_text="desk mode draft ZQXCANARY – café")
    # cron (must be excluded)
    add_session(db, "cron_job1_ffffff", "cron", d(1, 15, 0), session_key="agent:cron:job1")
    add_msgs(db, "cron_job1_ffffff", d(1, 15, 0), 2)
    # to be deleted in the delete test
    add_session(db, "20261017_080000_deadbe", "telegram", d(3, 8, 0), title="ZQXCANARY delete me")
    add_msgs(db, "20261017_080000_deadbe", d(3, 8, 0), 2)
    # active (last activity 5 min before NOW)
    add_session(db, "20261020_115000_acace1", "telegram", NOW - datetime.timedelta(minutes=10), title="ZQXCANARY active")
    add_msgs(db, "20261020_115000_acace1", NOW - datetime.timedelta(minutes=10), 3, gap_s=100)
    # very short test session (excluded via exclude file in tests)
    add_session(db, "20261019_200000_5ee5ee", "telegram", d(1, 20, 0), title="ZQXCANARY short")
    add_msgs(db, "20261019_200000_5ee5ee", d(1, 20, 0), 1)
    db.commit()
    db.close()
    return path


if __name__ == "__main__":
    sc = build_gate()
    print(f"gate scenarios: {len(sc)}")
    for s in sc:
        print(f"  {s['name']:14} expect={s['expect']:8} {s['note']}")
    print("synthetic export db:", build_export())
