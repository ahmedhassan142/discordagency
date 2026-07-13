"""
Lead database — stores all leads in a JSON file.
Each lead has: Discord user ID, username, conversation history, score, status, timestamp.
"""
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

LEADS_FILE = Path(__file__).parent / "leads.json"


def _load_leads() -> dict:
    """Load all leads from JSON file."""
    if not LEADS_FILE.exists():
        return {}
    try:
        with open(LEADS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def _save_leads(leads: dict) -> None:
    """Save leads dict to JSON file."""
    with open(LEADS_FILE, "w", encoding="utf-8") as f:
        json.dump(leads, f, indent=2, ensure_ascii=False)


def get_or_create_lead(user_id: int, username: str) -> dict:
    """Get an existing lead or create a new one."""
    leads = _load_leads()
    key = str(user_id)

    if key not in leads:
        leads[key] = {
            "user_id": user_id,
            "username": username,
            "score": 0,
            "status": "new",  # new, qualifying, qualified, hot, warm, cold, closed
            "stage": "intro",  # intro, budget, timeline, project, use_case, pitch, booking
            "conversation": [],
            "qualifying_answers": {},
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "notified_owner": False,
            "notes": "",
        }
        _save_leads(leads)

    return leads[key]


def update_lead(user_id: int, **kwargs) -> dict:
    """Update a lead's fields."""
    leads = _load_leads()
    key = str(user_id)

    if key not in leads:
        return {}

    for k, v in kwargs.items():
        leads[key][k] = v

    leads[key]["updated_at"] = datetime.utcnow().isoformat()
    _save_leads(leads)
    return leads[key]


def add_message_to_lead(user_id: int, role: str, content: str) -> None:
    """Add a message to the lead's conversation history."""
    leads = _load_leads()
    key = str(user_id)

    if key not in leads:
        return

    leads[key]["conversation"].append({
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow().isoformat(),
    })

    # Keep only the last 50 messages to avoid huge files
    if len(leads[key]["conversation"]) > 50:
        leads[key]["conversation"] = leads[key]["conversation"][-50:]

    leads[key]["updated_at"] = datetime.utcnow().isoformat()
    _save_leads(leads)


def get_lead(user_id: int) -> Optional[dict]:
    """Get a single lead by user ID."""
    leads = _load_leads()
    return leads.get(str(user_id))


def get_all_leads() -> dict:
    """Get all leads."""
    return _load_leads()


def get_leads_by_status(status: str) -> list:
    """Get all leads with a specific status."""
    leads = _load_leads()
    return [lead for lead in leads.values() if lead.get("status") == status]


def get_hot_leads() -> list:
    """Get all hot leads."""
    return get_leads_by_status("hot")


def get_lead_stats() -> dict:
    """Get summary stats of all leads."""
    leads = _load_leads().values()
    return {
        "total": len(leads),
        "new": sum(1 for l in leads if l.get("status") == "new"),
        "qualifying": sum(1 for l in leads if l.get("status") == "qualifying"),
        "hot": sum(1 for l in leads if l.get("status") == "hot"),
        "warm": sum(1 for l in leads if l.get("status") == "warm"),
        "cold": sum(1 for l in leads if l.get("status") == "cold"),
        "closed": sum(1 for l in leads if l.get("status") == "closed"),
    }


def reset_lead(user_id: int) -> None:
    """Reset a lead's conversation (keep the user record)."""
    leads = _load_leads()
    key = str(user_id)
    if key in leads:
        leads[key]["conversation"] = []
        leads[key]["score"] = 0
        leads[key]["status"] = "new"
        leads[key]["stage"] = "intro"
        leads[key]["qualifying_answers"] = {}
        leads[key]["notified_owner"] = False
        leads[key]["updated_at"] = datetime.utcnow().isoformat()
        _save_leads(leads)
