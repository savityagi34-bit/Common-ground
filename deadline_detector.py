"""Campus Deadline Collision Detector (command line, SQLite storage).

Usage examples:
  python deadline_detector.py add "Physics lab record" Physics "Lab record" 2026-12-04 3 Medium
  python deadline_detector.py list
  python deadline_detector.py check --window 2
  python deadline_detector.py done 1
"""
import argparse
import sqlite3
from collections import defaultdict
from datetime import date, datetime, timedelta

DB = "deadlines.db"
WEIGHT = {"High": 1.5, "Medium": 1.0, "Low": 0.75}
TYPES = ["Assignment", "Lab record", "Quiz", "Presentation", "Project milestone", "Other"]


def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, subject TEXT NOT NULL,
        type TEXT NOT NULL, due TEXT NOT NULL, hours REAL NOT NULL,
        priority TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)""")
    return con


def parse_date(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise SystemExit(f"Invalid date '{text}'. Use YYYY-MM-DD.")


def score(task):
    return task["hours"] * WEIGHT[task["priority"]]


def level(tasks):
    total = sum(score(t) for t in tasks)
    if len(tasks) >= 3 or total >= 10:
        return "High workload"
    if len(tasks) >= 2 or total >= 5:
        return "Moderate"
    return "Light"


def open_by_date(con):
    groups = defaultdict(list)
    for t in con.execute("SELECT * FROM tasks WHERE done=0 ORDER BY due"):
        groups[t["due"]].append(t)
    return groups


def cmd_add(a):
    if a.priority not in WEIGHT:
        raise SystemExit("Priority must be High, Medium or Low.")
    if not 0.5 <= a.hours <= 40:
        raise SystemExit("Hours must be between 0.5 and 40.")
    parse_date(a.due)
    with connect() as con:
        con.execute("INSERT INTO tasks(title,subject,type,due,hours,priority) VALUES(?,?,?,?,?,?)",
                    (a.title, a.subject, a.type, a.due, a.hours, a.priority))
    print("Task added.")


def cmd_list(a):
    with connect() as con:
        rows = con.execute("SELECT * FROM tasks ORDER BY due").fetchall()
    for t in rows:
        if a.search and a.search.lower() not in (t["title"] + t["subject"]).lower():
            continue
        mark = "x" if t["done"] else " "
        print(f"[{mark}] #{t['id']:<3} {t['due']}  {t['title']} ({t['subject']}, {t['type']}, "
              f"{t['hours']}h, {t['priority']})")


def cmd_check(a):
    today = date.today()
    with connect() as con:
        groups = open_by_date(con)
    upcoming = sorted(d for d in groups if parse_date(d) >= today)
    clashes = [d for d in upcoming if len(groups[d]) >= 2]
    print("== Collisions (2+ tasks on one date) ==")
    for d in clashes:
        names = ", ".join(t["title"] for t in groups[d])
        print(f"{d}: {len(groups[d])} tasks, {level(groups[d])}  ->  {names}")
    if not clashes:
        print("None found.")
    if a.window > 0:
        print(f"\n== Busy stretches (within {a.window} days) ==")
        best = None
        for d in upcoming:
            end = (parse_date(d) + timedelta(days=a.window)).isoformat()
            tasks = [t for k in upcoming if d <= k <= end for t in groups[k]]
            span = {t["due"] for t in tasks}
            s = sum(score(t) for t in tasks)
            if len(span) > 1 and (len(tasks) >= 3 or s >= 10) and (best is None or s > best[0]):
                best = (s, d, max(span), len(tasks), sum(t["hours"] for t in tasks))
        print("None found." if not best else
              f"{best[1]} to {best[2]}: {best[3]} tasks, {best[4]:g} hours")
    print("\n== Plan ahead ==")
    for d in clashes[:3]:
        top = max(groups[d], key=score)
        start = max(today, parse_date(d) - timedelta(days=max(2, int(-(-top["hours"] // 2)))))
        print(f"Start '{top['title']}' by {start} ({len(groups[d])} tasks due {d}).")


def cmd_done(a):
    with connect() as con:
        n = con.execute("UPDATE tasks SET done=1-done WHERE id=?", (a.id,)).rowcount
    print("Updated." if n else "No task with that id.")


def cmd_delete(a):
    with connect() as con:
        n = con.execute("DELETE FROM tasks WHERE id=?", (a.id,)).rowcount
    print("Deleted." if n else "No task with that id.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("add")
    x.add_argument("title"); x.add_argument("subject"); x.add_argument("type", choices=TYPES)
    x.add_argument("due"); x.add_argument("hours", type=float); x.add_argument("priority")
    x.set_defaults(f=cmd_add)
    x = s.add_parser("list"); x.add_argument("--search"); x.set_defaults(f=cmd_list)
    x = s.add_parser("check"); x.add_argument("--window", type=int, default=2); x.set_defaults(f=cmd_check)
    for name, fn in (("done", cmd_done), ("delete", cmd_delete)):
        x = s.add_parser(name); x.add_argument("id", type=int); x.set_defaults(f=fn)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
