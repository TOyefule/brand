import sqlite3
from datetime import date

from rich.columns import Columns
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .config import REMINDER_LOOKAHEAD_DAYS, STARTUP_DEADLINE_DAYS

console = Console()

_STATUS_COLORS = {
    "RESEARCHING": "cyan",
    "APPLIED":     "blue",
    "SECONDARY":   "yellow",
    "INTERVIEW":   "magenta",
    "ACCEPTED":    "green",
    "REJECTED":    "red",
    "WAITLISTED":  "orange3",
}

_CATEGORY_COLORS = {
    "PLAN":     "cyan",
    "STUDY":    "blue",
    "EXECUTE":  "yellow",
    "RESEARCH": "magenta",
    "APPLY":    "green",
}


def _days_until(deadline: str) -> int:
    try:
        d = date.fromisoformat(deadline)
        return (d - date.today()).days
    except ValueError:
        return 9999


def _pipeline_table(conn: sqlite3.Connection) -> Table:
    rows = conn.execute(
        "SELECT status, COUNT(*) as cnt FROM schools GROUP BY status ORDER BY cnt DESC"
    ).fetchall()
    table = Table(title="Application Pipeline", show_header=True, header_style="bold white")
    table.add_column("Status", style="bold")
    table.add_column("Count", justify="right")
    for r in rows:
        color = _STATUS_COLORS.get(r["status"], "white")
        table.add_row(Text(r["status"], style=color), str(r["cnt"]))
    total = conn.execute("SELECT COUNT(*) as cnt FROM schools").fetchone()["cnt"]
    table.add_section()
    table.add_row("TOTAL", str(total))
    return table


def _deadlines_table(conn: sqlite3.Connection) -> Table:
    rows = conn.execute(
        """SELECT name, deadline, status FROM schools
           WHERE deadline IS NOT NULL AND deadline >= date('now')
             AND deadline <= date('now', ?)
           ORDER BY deadline ASC""",
        (f"+{STARTUP_DEADLINE_DAYS} days",),
    ).fetchall()
    table = Table(title=f"Deadlines (next {STARTUP_DEADLINE_DAYS} days)", show_header=True, header_style="bold white")
    table.add_column("School")
    table.add_column("Deadline")
    table.add_column("Days Left", justify="right")
    table.add_column("Status")
    for r in rows:
        days = _days_until(r["deadline"])
        days_color = "red" if days <= 7 else "yellow" if days <= 14 else "green"
        color = _STATUS_COLORS.get(r["status"], "white")
        table.add_row(
            r["name"],
            r["deadline"],
            Text(str(days), style=days_color),
            Text(r["status"], style=color),
        )
    if not rows:
        table.add_row("No upcoming deadlines", "", "", "")
    return table


def _tasks_table(conn: sqlite3.Connection) -> Table:
    rows = conn.execute(
        "SELECT category, COUNT(*) as cnt FROM tasks WHERE completed=0 GROUP BY category ORDER BY category"
    ).fetchall()
    table = Table(title="Pending Tasks", show_header=True, header_style="bold white")
    table.add_column("Category", style="bold")
    table.add_column("Pending", justify="right")
    for r in rows:
        color = _CATEGORY_COLORS.get(r["category"], "white")
        table.add_row(Text(r["category"], style=color), str(r["cnt"]))
    if not rows:
        table.add_row("No pending tasks", "")
    return table


def _mcat_table(conn: sqlite3.Connection) -> Table:
    rows = conn.execute(
        """SELECT session_date, topic, section, duration_mins, score
           FROM mcat_sessions ORDER BY created_at DESC LIMIT 3"""
    ).fetchall()
    table = Table(title="Recent MCAT Activity", show_header=True, header_style="bold white")
    table.add_column("Date")
    table.add_column("Topic")
    table.add_column("Section")
    table.add_column("Duration")
    table.add_column("Score")
    for r in rows:
        table.add_row(
            r["session_date"] or "—",
            r["topic"],
            r["section"] or "—",
            f"{r['duration_mins']}m" if r["duration_mins"] else "—",
            str(r["score"]) if r["score"] else "—",
        )
    if not rows:
        table.add_row("No sessions logged yet", "", "", "", "")
    return table


def _check_reminders(conn: sqlite3.Connection) -> list[str]:
    today = date.today().isoformat()
    lookahead = f"+{REMINDER_LOOKAHEAD_DAYS} days"
    alerts: list[str] = []

    # One-time and deadline reminders coming up
    rows = conn.execute(
        """SELECT id, title, reminder_type, trigger_date FROM reminders
           WHERE active = 1
             AND reminder_type IN ('DEADLINE','ONE_TIME')
             AND trigger_date IS NOT NULL
             AND trigger_date >= date('now')
             AND trigger_date <= date('now', ?)
           ORDER BY trigger_date ASC""",
        (lookahead,),
    ).fetchall()
    for r in rows:
        days = _days_until(r["trigger_date"])
        alerts.append(f"[bold yellow]Reminder:[/] {r['title']} — in {days} day(s) ({r['trigger_date']})")

    # Recurring reminders not shown today
    recur_rows = conn.execute(
        """SELECT id, title, recurrence FROM reminders
           WHERE active = 1 AND reminder_type = 'RECURRING'
             AND (last_shown IS NULL OR last_shown < date('now'))""",
    ).fetchall()
    for r in recur_rows:
        alerts.append(f"[bold blue]Recurring:[/] {r['title']} ({r['recurrence']})")
        conn.execute("UPDATE reminders SET last_shown = ? WHERE id = ?", (today, r["id"]))
    conn.commit()
    return alerts


def render_startup_dashboard(conn: sqlite3.Connection) -> None:
    console.rule("[bold magenta]Med School Application Agent[/bold magenta]")

    alerts = _check_reminders(conn)
    if alerts:
        alert_text = "\n".join(alerts)
        console.print(Panel(alert_text, title="[bold red]Reminders[/bold red]", border_style="red"))

    school_count = conn.execute("SELECT COUNT(*) as cnt FROM schools").fetchone()["cnt"]
    if school_count == 0:
        console.print(Panel(
            "[dim]No schools tracked yet. Tell me which schools you're interested in and I'll add them![/dim]",
            title="Getting Started",
            border_style="dim",
        ))
    else:
        console.print(
            Columns([_pipeline_table(conn), _deadlines_table(conn)], expand=True)
        )
        console.print(
            Columns([_tasks_table(conn), _mcat_table(conn)], expand=True)
        )

    console.rule()
    console.print(
        "[dim]Type your message to chat  •  /dashboard — refresh  •  /help — show commands  •  /quit — exit[/dim]"
    )
    console.print()
