"""用 SQLite 持久化借阅说明的草稿、审批和验证状态。"""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "react-agent" / "rules.json"
SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    source_id TEXT NOT NULL,
    title TEXT NOT NULL,
    loan_days INTEGER NOT NULL,
    priority INTEGER NOT NULL,
    first_draft_days INTEGER NOT NULL,
    state TEXT NOT NULL DEFAULT 'queued',
    draft_days INTEGER,
    approved_days INTEGER,
    result TEXT
);
CREATE TABLE IF NOT EXISTS events (
    sequence INTEGER PRIMARY KEY,
    job_id TEXT NOT NULL REFERENCES jobs(id),
    state TEXT NOT NULL,
    note TEXT NOT NULL
);
"""


def connect(path: Path, create: bool = False) -> sqlite3.Connection:
    if not create and not path.is_file():
        raise ValueError("请先用 enqueue 建立练习数据库")
    mode = "rwc" if create else "rw"
    db = sqlite3.connect(f"{path.resolve().as_uri()}?mode={mode}", uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def log(db: sqlite3.Connection, job_id: str, state: str, note: str) -> dict:
    db.execute("INSERT INTO events (job_id, state, note) VALUES (?, ?, ?)", (job_id, state, note))
    return {"job_id": job_id, "state": state, "note": note}


def enqueue(db: sqlite3.Connection, job_id: str, spec: dict, rule: dict) -> dict:
    db.executescript(SCHEMA)
    with db:
        inserted = db.execute(
            """INSERT INTO jobs (id, source_id, title, loan_days, priority, first_draft_days)
               VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO NOTHING""",
            (job_id, spec["source_id"], rule["title"], rule["loan_days"], spec["priority"], spec["first_draft_days"]),
        )
        if inserted.rowcount == 0:
            return {"job_id": job_id, "state": "already_queued"}
        return log(db, job_id, "queued", "已保存本次任务的规则快照")


def advance(
    db: sqlite3.Connection, row: sqlite3.Row, state: str, note: str,
    *, draft_days: int | None = None, approved_days: int | None = None, result: str | None = None,
) -> dict:
    days = row["draft_days"] if draft_days is None else draft_days
    approved = row["approved_days"] if approved_days is None else approved_days
    db.execute(
        "UPDATE jobs SET state = ?, draft_days = ?, approved_days = ?, result = ? WHERE id = ?",
        (state, days, approved, result, row["id"]),
    )
    return log(db, row["id"], state, note)


def tick(db: sqlite3.Connection) -> dict:
    with db:
        # 持写锁领取一个任务，将状态和事件一起提交。
        db.execute("BEGIN IMMEDIATE")
        job = db.execute(
            """SELECT * FROM jobs WHERE state IN ('queued', 'revision', 'review', 'approved')
               ORDER BY priority DESC, id LIMIT 1""",
        ).fetchone()
        if job is None:
            return {"state": "idle", "note": "没有可推进的任务"}
        state = job["state"]
        if state == "queued":
            return advance(db, job, "review", "已写入草稿槽", draft_days=job["first_draft_days"])
        if state == "revision":
            return advance(db, job, "review", "已根据规则快照修订草稿", draft_days=job["loan_days"])
        if state == "review":
            if job["draft_days"] != job["loan_days"]:
                note = f"草稿为 {job['draft_days']} 天，规则为 {job['loan_days']} 天，退回修订"
                return advance(db, job, "revision", note)
            return advance(db, job, "awaiting_approval", "审校通过，等待人工审批")
        if job["draft_days"] != job["approved_days"] or job["draft_days"] != job["loan_days"]:
            return advance(db, job, "blocked", "验证失败，草稿与审批版本或规则快照不一致")
        result = f"{job['title']}初始借期 {job['loan_days']} 天。来源 [{job['source_id']}]。"
        return advance(db, job, "done", "已验证并保存结果", result=result)


def approve(db: sqlite3.Connection, job_id: str) -> dict:
    with db:
        db.execute("BEGIN IMMEDIATE")
        job = db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if job is None:
            raise ValueError(f"任务 {job_id} 尚未入队")
        if job["state"] in {"approved", "done"}:
            return {"job_id": job_id, "state": "already_approved"}
        if job["state"] != "awaiting_approval":
            raise ValueError(f"任务 {job_id} 的状态为 {job['state']}，此时不能审批")
        return advance(db, job, "approved", "已记录本次审批的草稿版本", approved_days=job["draft_days"])


def status(db: sqlite3.Connection) -> dict:
    with db:
        db.execute("BEGIN")
        return {
            "jobs": [dict(row) for row in db.execute("SELECT * FROM jobs ORDER BY priority DESC, id")],
            "events": [dict(row) for row in db.execute("SELECT * FROM events ORDER BY sequence")],
        }


def main() -> int:
    jobs = json.loads((HERE / "jobs.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="练习专用 SQLite 路径")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("enqueue").add_argument("job", choices=jobs)
    commands.add_parser("tick")
    commands.add_parser("approve").add_argument("job", choices=jobs)
    commands.add_parser("status")
    args = parser.parse_args()
    try:
        with closing(connect(args.db, create=args.command == "enqueue")) as db:
            if args.command == "enqueue":
                spec = jobs[args.job]
                rules = json.loads(RULES.read_text(encoding="utf-8"))
                result = enqueue(db, args.job, spec, rules[spec["source_id"]])
            elif args.command == "tick":
                result = tick(db)
            elif args.command == "approve":
                result = approve(db, args.job)
            else:
                result = status(db)
    except (OSError, ValueError, sqlite3.Error) as exc:
        print(f"运行失败：{exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 1 if result.get("state") == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
