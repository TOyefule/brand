# Med School Application Agent

A Claude-powered AI agent that helps you get into medical school. It tracks your applications, manages tasks, sets reminders, logs MCAT study sessions, and coaches you through every stage of the process.

## Setup

```bash
cd med-school-agent
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your Anthropic API key
```

Get your API key at https://console.anthropic.com

## Run

```bash
python agent.py
# or
python -m med_school_agent
```

## What it does

Every time you launch, the agent shows a live dashboard:
- **Application pipeline** — how many schools at each status
- **Upcoming deadlines** — schools with deadlines in the next 30 days
- **Pending tasks** — broken down by phase (PLAN / STUDY / EXECUTE / RESEARCH / APPLY)
- **Recent MCAT activity** — your last 3 study sessions
- **Reminders** — anything due in the next 7 days

Then you chat naturally. The agent uses its tools to keep your data updated in real time.

## Slash commands

| Command | Action |
|---------|--------|
| `/dashboard` | Refresh the dashboard |
| `/help` | Show available commands and example prompts |
| `/quit` | Exit |

## Example conversations

```
You › Add Harvard Medical School, allopathic, average GPA 3.9, average MCAT 523, deadline October 1

You › I submitted my AMCAS today — update all my applied schools to APPLIED status

You › Create a task to write my personal statement, APPLY category, high priority, due July 15

You › Set a weekly Sunday reminder to review my school list

You › Log 2 hours of MCAT biochemistry B/B study today

You › What are my upcoming deadlines this month?

You › I just got an interview invite from Johns Hopkins!
```

## Data storage

All data is stored locally in `med_school.db` (SQLite). This file is gitignored — your application data stays private on your machine.

## Application pipeline statuses

`RESEARCHING` → `APPLIED` → `SECONDARY` → `INTERVIEW` → `ACCEPTED` / `REJECTED` / `WAITLISTED`

## Task categories

| Category | Use for |
|----------|---------|
| **PLAN** | Timeline planning, school list building, strategy |
| **STUDY** | MCAT prep, coursework, prerequisites |
| **EXECUTE** | Writing personal statements, secondary essays |
| **RESEARCH** | Investigating specific schools, shadowing, clinical hours |
| **APPLY** | Submitting applications, following up, interviews |
