import sqlite3
from datetime import date, datetime
from typing import Any


# ── helpers ──────────────────────────────────────────────────────────────────

def _ok(data: Any = None, message: str = "") -> dict:
    return {"success": True, "data": data, "message": message}


def _err(message: str) -> dict:
    return {"success": False, "data": None, "message": message}


def _row_to_dict(row: sqlite3.Row) -> dict:
    return dict(row)


# ── schools ──────────────────────────────────────────────────────────────────

def handle_add_school(inp: dict, conn: sqlite3.Connection) -> dict:
    try:
        conn.execute(
            """INSERT INTO schools (name, school_type, location, avg_gpa, avg_mcat, deadline, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                inp["name"],
                inp["school_type"].upper(),
                inp.get("location"),
                inp.get("avg_gpa"),
                inp.get("avg_mcat"),
                inp.get("deadline"),
                inp.get("notes"),
            ),
        )
        conn.commit()
        return _ok(message=f"Added {inp['name']} to your school list.")
    except sqlite3.IntegrityError:
        return _err(f"{inp['name']} is already in your school list.")


def handle_update_school(inp: dict, conn: sqlite3.Connection) -> dict:
    school_id = inp.get("school_id")
    if not school_id and inp.get("name"):
        row = conn.execute(
            "SELECT id FROM schools WHERE name LIKE ?", (f"%{inp['name']}%",)
        ).fetchone()
        if not row:
            return _err(f"No school matching '{inp['name']}' found.")
        school_id = row["id"]
    if not school_id:
        return _err("Provide school_id or name to identify the school.")

    fields = {}
    for col in ("status", "deadline", "avg_gpa", "avg_mcat", "location", "notes"):
        if col in inp and inp[col] is not None:
            fields[col] = inp[col]

    if not fields:
        return _err("No fields to update were provided.")

    set_clause = ", ".join(f"{k} = ?" for k in fields)
    set_clause += ", updated_at = datetime('now')"
    conn.execute(
        f"UPDATE schools SET {set_clause} WHERE id = ?",
        list(fields.values()) + [school_id],
    )
    conn.commit()
    return _ok(message=f"School id={school_id} updated: {', '.join(fields.keys())}.")


def handle_list_schools(inp: dict, conn: sqlite3.Connection) -> dict:
    status = inp.get("status", "ALL")
    school_type = inp.get("school_type", "ALL")
    query = "SELECT * FROM schools WHERE 1=1"
    params: list = []
    if status and status != "ALL":
        query += " AND status = ?"
        params.append(status.upper())
    if school_type and school_type != "ALL":
        query += " AND school_type = ?"
        params.append(school_type.upper())
    query += " ORDER BY deadline ASC, name ASC"
    rows = conn.execute(query, params).fetchall()
    return _ok(data=[_row_to_dict(r) for r in rows], message=f"{len(rows)} school(s) found.")


# ── tasks ─────────────────────────────────────────────────────────────────────

def handle_add_task(inp: dict, conn: sqlite3.Connection) -> dict:
    conn.execute(
        """INSERT INTO tasks (title, category, description, due_date, priority)
           VALUES (?, ?, ?, ?, ?)""",
        (
            inp["title"],
            inp["category"].upper(),
            inp.get("description"),
            inp.get("due_date"),
            inp.get("priority", "MEDIUM").upper(),
        ),
    )
    conn.commit()
    return _ok(message=f"Task '{inp['title']}' added to [{inp['category'].upper()}].")


def handle_complete_task(inp: dict, conn: sqlite3.Connection) -> dict:
    task_id = inp.get("task_id")
    if not task_id and inp.get("task_title"):
        rows = conn.execute(
            "SELECT id, title FROM tasks WHERE title LIKE ? AND completed = 0",
            (f"%{inp['task_title']}%",),
        ).fetchall()
        if not rows:
            return _err(f"No incomplete task matching '{inp['task_title']}' found.")
        if len(rows) > 1:
            matches = ", ".join(f"[{r['id']}] {r['title']}" for r in rows)
            return _err(f"Multiple matches — specify task_id: {matches}")
        task_id = rows[0]["id"]
    if not task_id:
        return _err("Provide task_id or task_title.")

    conn.execute(
        "UPDATE tasks SET completed = 1, completed_at = datetime('now') WHERE id = ?",
        (task_id,),
    )
    conn.commit()
    row = conn.execute("SELECT title FROM tasks WHERE id = ?", (task_id,)).fetchone()
    title = row["title"] if row else str(task_id)
    return _ok(message=f"Completed: '{title}'.")


def handle_list_tasks(inp: dict, conn: sqlite3.Connection) -> dict:
    category = inp.get("category", "ALL")
    priority = inp.get("priority", "ALL")
    completed = inp.get("completed")
    query = "SELECT * FROM tasks WHERE 1=1"
    params: list = []
    if category and category != "ALL":
        query += " AND category = ?"
        params.append(category.upper())
    if priority and priority != "ALL":
        query += " AND priority = ?"
        params.append(priority.upper())
    if completed is not None:
        query += " AND completed = ?"
        params.append(1 if completed else 0)
    query += " ORDER BY completed ASC, priority DESC, due_date ASC"
    rows = conn.execute(query, params).fetchall()
    return _ok(data=[_row_to_dict(r) for r in rows], message=f"{len(rows)} task(s) found.")


# ── reminders ────────────────────────────────────────────────────────────────

def handle_set_reminder(inp: dict, conn: sqlite3.Connection) -> dict:
    conn.execute(
        """INSERT INTO reminders
           (title, reminder_type, trigger_date, recurrence, recurrence_time, related_school_id)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            inp["title"],
            inp["reminder_type"].upper(),
            inp.get("trigger_date"),
            inp.get("recurrence"),
            inp.get("recurrence_time"),
            inp.get("related_school_id"),
        ),
    )
    conn.commit()
    return _ok(message=f"Reminder set: '{inp['title']}' ({inp['reminder_type']}).")


# ── dashboard ─────────────────────────────────────────────────────────────────

def handle_show_dashboard(inp: dict, conn: sqlite3.Connection) -> dict:
    pipeline = conn.execute(
        "SELECT status, COUNT(*) as cnt FROM schools GROUP BY status"
    ).fetchall()
    deadlines = conn.execute(
        """SELECT name, deadline, status FROM schools
           WHERE deadline IS NOT NULL AND deadline >= date('now')
           ORDER BY deadline ASC LIMIT 10"""
    ).fetchall()
    tasks = conn.execute(
        "SELECT category, COUNT(*) as cnt FROM tasks WHERE completed=0 GROUP BY category"
    ).fetchall()
    recent_mcat = conn.execute(
        "SELECT session_date, topic, section, duration_mins, score FROM mcat_sessions ORDER BY created_at DESC LIMIT 5"
    ).fetchall()
    return _ok(
        data={
            "pipeline": [_row_to_dict(r) for r in pipeline],
            "upcoming_deadlines": [_row_to_dict(r) for r in deadlines],
            "pending_tasks": [_row_to_dict(r) for r in tasks],
            "recent_mcat": [_row_to_dict(r) for r in recent_mcat],
        },
        message="Dashboard data retrieved.",
    )


# ── MCAT ──────────────────────────────────────────────────────────────────────

def handle_log_mcat_session(inp: dict, conn: sqlite3.Connection) -> dict:
    conn.execute(
        """INSERT INTO mcat_sessions (topic, section, duration_mins, score, session_date, notes)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            inp["topic"],
            inp["section"].upper() if inp.get("section") else None,
            inp.get("duration_mins"),
            inp.get("score"),
            inp.get("session_date", date.today().isoformat()),
            inp.get("notes"),
        ),
    )
    conn.commit()
    msg = f"Logged MCAT session: {inp['topic']} [{inp['section']}]"
    if inp.get("score"):
        msg += f" — score: {inp['score']}"
    if inp.get("duration_mins"):
        msg += f" ({inp['duration_mins']} min)"
    return _ok(message=msg + ".")


def handle_get_mcat_stats(inp: dict, conn: sqlite3.Connection) -> dict:
    days_back = inp.get("days_back", 30)
    since = f"date('now', '-{days_back} days')"
    sessions = conn.execute(
        f"SELECT * FROM mcat_sessions WHERE session_date >= {since} ORDER BY session_date DESC"
    ).fetchall()
    total_mins = sum(r["duration_mins"] or 0 for r in sessions)
    by_section: dict = {}
    fl_scores: list = []
    for r in sessions:
        sec = r["section"] or "UNKNOWN"
        by_section.setdefault(sec, {"sessions": 0, "mins": 0})
        by_section[sec]["sessions"] += 1
        by_section[sec]["mins"] += r["duration_mins"] or 0
        if r["section"] == "FL" and r["score"]:
            fl_scores.append({"date": r["session_date"], "score": r["score"]})
    return _ok(
        data={
            "period_days": days_back,
            "total_sessions": len(sessions),
            "total_hours": round(total_mins / 60, 1),
            "by_section": by_section,
            "fl_scores": fl_scores,
        },
        message=f"MCAT stats for last {days_back} days: {len(sessions)} sessions, {round(total_mins/60,1)}h total.",
    )


# ── deadlines ─────────────────────────────────────────────────────────────────

def handle_get_upcoming_deadlines(inp: dict, conn: sqlite3.Connection) -> dict:
    days = inp.get("days_ahead", 30)
    school_rows = conn.execute(
        """SELECT name, deadline, status, 'school' as type FROM schools
           WHERE deadline IS NOT NULL
             AND deadline >= date('now')
             AND deadline <= date('now', ? )
           ORDER BY deadline ASC""",
        (f"+{days} days",),
    ).fetchall()
    task_rows = conn.execute(
        """SELECT title as name, due_date as deadline, category as status, 'task' as type FROM tasks
           WHERE due_date IS NOT NULL AND completed = 0
             AND due_date >= date('now')
             AND due_date <= date('now', ?)
           ORDER BY due_date ASC""",
        (f"+{days} days",),
    ).fetchall()
    all_items = [_row_to_dict(r) for r in school_rows] + [_row_to_dict(r) for r in task_rows]
    all_items.sort(key=lambda x: x["deadline"])
    return _ok(data=all_items, message=f"{len(all_items)} deadline(s) in the next {days} days.")


# ── notes ─────────────────────────────────────────────────────────────────────

def handle_add_note(inp: dict, conn: sqlite3.Connection) -> dict:
    conn.execute(
        "INSERT INTO notes (title, content, tags, related_school_id) VALUES (?, ?, ?, ?)",
        (inp["title"], inp["content"], inp.get("tags"), inp.get("related_school_id")),
    )
    conn.commit()
    return _ok(message=f"Note saved: '{inp['title']}'.")


def handle_search_notes(inp: dict, conn: sqlite3.Connection) -> dict:
    query = "SELECT * FROM notes WHERE 1=1"
    params: list = []
    if inp.get("keyword"):
        query += " AND (title LIKE ? OR content LIKE ?)"
        params += [f"%{inp['keyword']}%", f"%{inp['keyword']}%"]
    if inp.get("tag"):
        query += " AND tags LIKE ?"
        params.append(f"%{inp['tag']}%")
    if inp.get("related_school_id"):
        query += " AND related_school_id = ?"
        params.append(inp["related_school_id"])
    query += " ORDER BY updated_at DESC"
    rows = conn.execute(query, params).fetchall()
    return _ok(data=[_row_to_dict(r) for r in rows], message=f"{len(rows)} note(s) found.")


# ── dispatcher ────────────────────────────────────────────────────────────────

_HANDLERS = {
    "add_school":            handle_add_school,
    "update_school":         handle_update_school,
    "list_schools":          handle_list_schools,
    "add_task":              handle_add_task,
    "complete_task":         handle_complete_task,
    "list_tasks":            handle_list_tasks,
    "set_reminder":          handle_set_reminder,
    "show_dashboard":        handle_show_dashboard,
    "log_mcat_session":      handle_log_mcat_session,
    "get_mcat_stats":        handle_get_mcat_stats,
    "get_upcoming_deadlines": handle_get_upcoming_deadlines,
    "add_note":              handle_add_note,
    "search_notes":          handle_search_notes,
}


def dispatch_tool(name: str, inp: dict, conn: sqlite3.Connection) -> dict:
    handler = _HANDLERS.get(name)
    if not handler:
        return _err(f"Unknown tool: {name}")
    try:
        return handler(inp, conn)
    except Exception as exc:
        return _err(f"Tool '{name}' error: {exc}")
