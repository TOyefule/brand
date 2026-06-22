from dataclasses import dataclass, field
from typing import Optional


@dataclass
class School:
    id: Optional[int]
    name: str
    school_type: str  # ALLOPATHIC | OSTEOPATHIC
    location: Optional[str] = None
    avg_gpa: Optional[float] = None
    avg_mcat: Optional[int] = None
    deadline: Optional[str] = None
    status: str = "RESEARCHING"
    notes: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass
class Task:
    id: Optional[int]
    title: str
    category: str  # PLAN | STUDY | EXECUTE | RESEARCH | APPLY
    description: Optional[str] = None
    due_date: Optional[str] = None
    completed: bool = False
    completed_at: Optional[str] = None
    priority: str = "MEDIUM"
    created_at: Optional[str] = None


@dataclass
class Reminder:
    id: Optional[int]
    title: str
    reminder_type: str  # DEADLINE | RECURRING | ONE_TIME
    trigger_date: Optional[str] = None
    recurrence: Optional[str] = None  # DAILY | WEEKLY | WEEKDAYS
    recurrence_time: Optional[str] = None
    last_shown: Optional[str] = None
    active: bool = True
    related_school_id: Optional[int] = None
    created_at: Optional[str] = None


@dataclass
class McatSession:
    id: Optional[int]
    topic: str
    section: str  # B/B | C/P | P/S | CARS | FL | REVIEW
    session_date: Optional[str] = None
    duration_mins: Optional[int] = None
    score: Optional[int] = None
    notes: Optional[str] = None
    created_at: Optional[str] = None


@dataclass
class Note:
    id: Optional[int]
    title: str
    content: str
    tags: Optional[str] = None
    related_school_id: Optional[int] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
