TOOLS = [
    {
        "name": "add_school",
        "description": "Add a new medical school to track in the application pipeline.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name":        {"type": "string", "description": "Full school name"},
                "school_type": {"type": "string", "enum": ["ALLOPATHIC", "OSTEOPATHIC"]},
                "location":    {"type": "string"},
                "avg_gpa":     {"type": "number", "description": "Average accepted GPA"},
                "avg_mcat":    {"type": "integer", "description": "Average accepted MCAT score"},
                "deadline":    {"type": "string", "description": "Application deadline YYYY-MM-DD"},
                "notes":       {"type": "string"},
            },
            "required": ["name", "school_type"],
        },
    },
    {
        "name": "update_school",
        "description": "Update a school's status, deadline, notes, or stats. Provide school_id or name to identify it.",
        "input_schema": {
            "type": "object",
            "properties": {
                "school_id":   {"type": "integer", "description": "ID from list_schools"},
                "name":        {"type": "string", "description": "Search by name if no ID"},
                "status":      {"type": "string", "enum": ["RESEARCHING", "APPLIED", "SECONDARY",
                                "INTERVIEW", "ACCEPTED", "REJECTED", "WAITLISTED"]},
                "deadline":    {"type": "string", "description": "YYYY-MM-DD"},
                "avg_gpa":     {"type": "number"},
                "avg_mcat":    {"type": "integer"},
                "location":    {"type": "string"},
                "notes":       {"type": "string"},
            },
        },
    },
    {
        "name": "list_schools",
        "description": "List tracked schools, optionally filtered by status or school type.",
        "input_schema": {
            "type": "object",
            "properties": {
                "status":      {"type": "string", "enum": ["RESEARCHING", "APPLIED", "SECONDARY",
                                "INTERVIEW", "ACCEPTED", "REJECTED", "WAITLISTED", "ALL"]},
                "school_type": {"type": "string", "enum": ["ALLOPATHIC", "OSTEOPATHIC", "ALL"]},
            },
        },
    },
    {
        "name": "add_task",
        "description": "Create a task in one of the five categories: PLAN, STUDY, EXECUTE, RESEARCH, APPLY.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title":       {"type": "string"},
                "category":    {"type": "string", "enum": ["PLAN", "STUDY", "EXECUTE", "RESEARCH", "APPLY"]},
                "description": {"type": "string"},
                "due_date":    {"type": "string", "description": "YYYY-MM-DD"},
                "priority":    {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"]},
            },
            "required": ["title", "category"],
        },
    },
    {
        "name": "complete_task",
        "description": "Mark a task as completed by ID or fuzzy title search.",
        "input_schema": {
            "type": "object",
            "properties": {
                "task_id":    {"type": "integer"},
                "task_title": {"type": "string", "description": "Partial title to search if no ID"},
            },
        },
    },
    {
        "name": "list_tasks",
        "description": "List tasks filtered by category, completion, or priority.",
        "input_schema": {
            "type": "object",
            "properties": {
                "category":  {"type": "string", "enum": ["PLAN", "STUDY", "EXECUTE", "RESEARCH", "APPLY", "ALL"]},
                "completed": {"type": "boolean"},
                "priority":  {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "ALL"]},
            },
        },
    },
    {
        "name": "set_reminder",
        "description": "Set a reminder. DEADLINE fires once near a date; RECURRING fires on a schedule; ONE_TIME fires once on an exact date.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title":             {"type": "string"},
                "reminder_type":     {"type": "string", "enum": ["DEADLINE", "RECURRING", "ONE_TIME"]},
                "trigger_date":      {"type": "string", "description": "YYYY-MM-DD for DEADLINE or ONE_TIME"},
                "recurrence":        {"type": "string", "enum": ["DAILY", "WEEKLY", "WEEKDAYS"],
                                      "description": "Required for RECURRING"},
                "recurrence_time":   {"type": "string", "description": "HH:MM 24h format"},
                "related_school_id": {"type": "integer"},
            },
            "required": ["title", "reminder_type"],
        },
    },
    {
        "name": "show_dashboard",
        "description": "Display the full application dashboard: pipeline counts, upcoming deadlines, task summary, and MCAT activity.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "log_mcat_session",
        "description": "Log an MCAT study session or full-length practice test score.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic":          {"type": "string", "description": "Topic or test name studied"},
                "section":        {"type": "string", "enum": ["B/B", "C/P", "P/S", "CARS", "FL", "REVIEW"]},
                "duration_mins":  {"type": "integer"},
                "score":          {"type": "integer", "description": "Scaled score for FL; omit for study sessions"},
                "session_date":   {"type": "string", "description": "YYYY-MM-DD; defaults to today"},
                "notes":          {"type": "string"},
            },
            "required": ["topic", "section"],
        },
    },
    {
        "name": "get_mcat_stats",
        "description": "Show MCAT study progress: total hours, sessions per section, full-length score trend.",
        "input_schema": {
            "type": "object",
            "properties": {
                "days_back": {"type": "integer", "description": "Limit stats to last N days; default 30"},
            },
        },
    },
    {
        "name": "get_upcoming_deadlines",
        "description": "List all school application deadlines and task due dates in the next N days.",
        "input_schema": {
            "type": "object",
            "properties": {
                "days_ahead": {"type": "integer", "description": "Default 30"},
            },
        },
    },
    {
        "name": "add_note",
        "description": "Save a free-form note, optionally linked to a school.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title":             {"type": "string"},
                "content":           {"type": "string"},
                "tags":              {"type": "string", "description": "Comma-separated tags e.g. 'interview,research'"},
                "related_school_id": {"type": "integer"},
            },
            "required": ["title", "content"],
        },
    },
    {
        "name": "search_notes",
        "description": "Search notes by keyword, tag, or linked school.",
        "input_schema": {
            "type": "object",
            "properties": {
                "keyword":           {"type": "string"},
                "tag":               {"type": "string"},
                "related_school_id": {"type": "integer"},
            },
        },
    },
]
