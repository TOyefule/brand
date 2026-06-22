import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

ANTHROPIC_API_KEY: str = os.environ.get("ANTHROPIC_API_KEY", "")
MODEL: str = os.environ.get("MODEL", "claude-sonnet-4-6")
DB_PATH: Path = Path(__file__).parent.parent / "med_school.db"
HISTORY_FILE: Path = Path.home() / ".med_agent_history"
MAX_HISTORY_TURNS: int = 20
STARTUP_DEADLINE_DAYS: int = 30
REMINDER_LOOKAHEAD_DAYS: int = 7
