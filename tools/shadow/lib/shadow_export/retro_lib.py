"""Shared read-only helpers over Hermes' state.db for the shadow retro gate and the vault export.

stdlib only. Never writes to the database.
"""
import datetime
import sqlite3

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
CHARS_PER_TOKEN = 3.8


def open_ro(path):
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def is_cron(sess):
    """Cron / gate / retro-job sessions: never counted, never exported as sessions."""
    blob = " ".join(str(sess.get(k) or "") for k in ("source", "created_source", "session_key")).lower()
    return "cron" in blob or str(sess.get("id") or "").startswith("cron")


def parse_iso(s):
    d = datetime.datetime.fromisoformat(s)
    if d.tzinfo is None:
        d = d.replace(tzinfo=datetime.timezone.utc)
    return d


def month_key(dt):
    return dt.astimezone(IST).strftime("%Y-%m")


def list_sessions(db):
    cur = db.execute(
        "select id, source, created_source, session_key, title, model, started_at, last_activity_at, ended_at, "
        "coalesce(hidden,0) from sessions order by started_at"
    )
    cols = ["id", "source", "created_source", "session_key", "title", "model", "started_at",
            "last_activity_at", "ended_at", "hidden"]
    return [dict(zip(cols, r)) for r in cur]


def session_messages(db, sid):
    """User + assistant messages with real text, in order. Skips tool rows, meta rows and compaction summaries."""
    cur = db.execute(
        "select role, content, timestamp, id from messages where session_id=? and role in ('user','assistant') "
        "and content is not null and trim(content)<>'' and coalesce(_compressed_summary,0)=0 "
        "order by timestamp, id", (sid,))
    return [{"role": r[0], "content": r[1], "ts": r[2], "id": r[3]} for r in cur]


def volume_since(db, since_ts):
    """(user_turns, est_tokens, last_user_ts) over non-cron sessions; since_ts is epoch seconds."""
    turns = 0
    chars = 0
    last_user = None
    for s in list_sessions(db):
        if is_cron(s):
            continue
        for m in session_messages(db, s["id"]):
            if m["role"] == "user" and (last_user is None or m["ts"] > last_user):
                last_user = m["ts"]
            if m["ts"] is None or m["ts"] <= since_ts:
                continue
            chars += len(m["content"])
            if m["role"] == "user":
                turns += 1
    return turns, int(chars / CHARS_PER_TOKEN), last_user
