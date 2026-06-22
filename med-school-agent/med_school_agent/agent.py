import json
import sys
import uuid
from datetime import date

import anthropic
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.spinner import Spinner
from rich.live import Live

from .config import (
    ANTHROPIC_API_KEY,
    HISTORY_FILE,
    MAX_HISTORY_TURNS,
    MODEL,
)
from .dashboard import render_startup_dashboard, console
from .db import get_connection, run_migrations
from .tool_handlers import dispatch_tool
from .tools import TOOLS

_SYSTEM_PROMPT = """\
You are a dedicated medical school application advisor and study coach for Tolani Oyefule.
Today is {today}.

Your job: help Tolani get into medical school. You manage applications, tasks, reminders, MCAT study logs, and notes using the tools available to you.

Guidelines:
- Use tools immediately when something should be tracked — don't just describe it, do it.
- Proactively suggest next steps when you notice gaps (e.g., no deadlines set, no MCAT sessions logged).
- Be encouraging and honest. Medical school is competitive; realism helps.
- When Tolani mentions a school, check if it's already tracked before adding.
- Always acknowledge completed tasks with positive reinforcement.
- For study planning, focus on high-yield MCAT topics and application timeline milestones.
- When asked for advice, be specific and actionable — not generic.
"""

_HELP_TEXT = """\
## Commands
- **/dashboard** — refresh the startup dashboard
- **/help** — show this message
- **/quit** or **/exit** — exit the agent

## What I can do
- Track medical schools in your pipeline (add, update status, set deadlines)
- Manage tasks across 5 phases: **PLAN**, **STUDY**, **EXECUTE**, **RESEARCH**, **APPLY**
- Set reminders for deadlines and recurring study sessions
- Log MCAT study sessions and track your FL score progress
- Save notes linked to specific schools
- Show you a dashboard of your full application status

## Example prompts
- "Add Harvard Medical School as allopathic, deadline October 1"
- "I just submitted my AMCAS — mark all applied schools as APPLIED"
- "Create a task to write my personal statement, APPLY category, high priority, due July 1"
- "Log 3 hours of MCAT C/P study today"
- "What are my upcoming deadlines?"
- "Set a weekly Sunday reminder to review my school list"
"""


class AgentLoop:
    def __init__(self) -> None:
        if not ANTHROPIC_API_KEY:
            console.print("[bold red]Error:[/bold red] ANTHROPIC_API_KEY is not set.")
            console.print("Copy .env.example to .env and add your API key, then try again.")
            sys.exit(1)
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        self.session_id = str(uuid.uuid4())
        self.conn = get_connection()
        run_migrations(self.conn)

    def _load_history(self) -> list[dict]:
        rows = self.conn.execute(
            """SELECT role, content FROM conversation_history
               ORDER BY created_at DESC LIMIT ?""",
            (MAX_HISTORY_TURNS * 2,),
        ).fetchall()
        rows = list(reversed(rows))
        messages = []
        for row in rows:
            try:
                content = json.loads(row["content"])
            except (json.JSONDecodeError, TypeError):
                content = row["content"]
            messages.append({"role": row["role"], "content": content})
        return messages

    def _save_turn(self, role: str, content) -> None:
        self.conn.execute(
            "INSERT INTO conversation_history (session_id, role, content) VALUES (?, ?, ?)",
            (self.session_id, role, json.dumps(content)),
        )
        # Keep only last MAX_HISTORY_TURNS * 2 rows
        self.conn.execute(
            """DELETE FROM conversation_history WHERE id IN (
               SELECT id FROM conversation_history ORDER BY created_at DESC
               LIMIT -1 OFFSET ?)""",
            (MAX_HISTORY_TURNS * 2,),
        )
        self.conn.commit()

    def _call_api(self, messages: list[dict]) -> anthropic.types.Message:
        return self.client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=_SYSTEM_PROMPT.format(today=date.today().isoformat()),
            tools=TOOLS,
            messages=messages,
        )

    def _run_tool_use_loop(self, messages: list[dict], response) -> tuple[list[dict], str]:
        while response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    with Live(Spinner("dots", text=f"[dim]{block.name}…[/dim]"), console=console, transient=True):
                        result = dispatch_tool(block.name, block.input, self.conn)

                    status = "[green]✓[/green]" if result["success"] else "[red]✗[/red]"
                    console.print(f"  {status} [dim]{block.name}:[/dim] {result['message']}")
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result),
                    })

            messages = messages + [
                {"role": "assistant", "content": response.content},
                {"role": "user", "content": tool_results},
            ]
            response = self._call_api(messages)

        return messages, response

    def run(self) -> None:
        render_startup_dashboard(self.conn)
        messages = self._load_history()

        session = PromptSession(
            history=FileHistory(str(HISTORY_FILE)),
            message="You › ",
        )

        while True:
            try:
                user_input = session.prompt().strip()
            except (EOFError, KeyboardInterrupt):
                console.print("\n[dim]Goodbye! Good luck with your applications.[/dim]")
                break

            if not user_input:
                continue

            lower = user_input.lower()
            if lower in ("/quit", "/exit", "quit", "exit"):
                console.print("[dim]Goodbye! Good luck with your applications.[/dim]")
                break
            if lower == "/dashboard":
                render_startup_dashboard(self.conn)
                continue
            if lower == "/help":
                console.print(Markdown(_HELP_TEXT))
                continue

            messages.append({"role": "user", "content": user_input})

            try:
                with Live(Spinner("dots", text="[dim]Thinking…[/dim]"), console=console, transient=True):
                    response = self._call_api(messages)

                messages, response = self._run_tool_use_loop(messages, response)

                final_text = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        final_text += block.text

                if final_text:
                    console.print(Panel(Markdown(final_text), border_style="blue", padding=(0, 1)))

                # Persist this turn
                self._save_turn("user", user_input)
                self._save_turn("assistant", final_text or "[tool use only]")

                # Keep in-memory messages in sync (trim to last MAX_HISTORY_TURNS pairs)
                if len(messages) > MAX_HISTORY_TURNS * 2:
                    messages = messages[-(MAX_HISTORY_TURNS * 2):]

            except anthropic.APIConnectionError:
                console.print("[red]Connection error. Check your network and try again.[/red]")
            except anthropic.AuthenticationError:
                console.print("[red]Invalid API key. Check your .env file.[/red]")
                break
            except anthropic.RateLimitError:
                console.print("[yellow]Rate limit hit. Wait a moment and try again.[/yellow]")
            except Exception as exc:
                console.print(f"[red]Unexpected error:[/red] {exc}")
