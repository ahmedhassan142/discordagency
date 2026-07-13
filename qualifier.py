"""
Lead scoring logic.
Analyzes the conversation and qualifying answers to assign a score (0-100).
"""
from leads import get_lead, update_lead


# Scoring weights (total = 100)
SCORING_CRITERIA = {
    "budget": 30,       # How much budget they have
    "timeline": 20,     # How soon they want to start
    "project_fit": 25,  # How well their project matches our services
    "authority": 15,    # Are they the decision-maker?
    "engagement": 10,   # How engaged are they in the conversation?
}


def calculate_score(lead: dict) -> int:
    """
    Calculate a lead score (0-100) based on qualifying answers.
    """
    score = 0
    answers = lead.get("qualifying_answers", {})

    # === Budget scoring (max 30) ===
    budget = str(answers.get("budget", "")).lower()
    if any(x in budget for x in ["50k", "50,000", "$50", "100k", "100,000"]):
        score += 30
    elif any(x in budget for x in ["25k", "25,000", "$25"]):
        score += 25
    elif any(x in budget for x in ["10k", "10,000", "$10"]):
        score += 20
    elif any(x in budget for x in ["5k", "5,000", "$5"]):
        score += 15
    elif any(x in budget for x in ["3k", "3,000", "$3"]):
        score += 10
    elif budget and "don't know" not in budget and "not sure" not in budget:
        score += 5

    # === Timeline scoring (max 20) ===
    timeline = str(answers.get("timeline", "")).lower()
    if any(x in timeline for x in ["asap", "immediately", "now", "this week", "urgent"]):
        score += 20
    elif any(x in timeline for x in ["2 weeks", "this month", "1 month"]):
        score += 18
    elif any(x in timeline for x in ["1 month", "30 days", "next month"]):
        score += 15
    elif any(x in timeline for x in ["2 months", "60 days", "quarter"]):
        score += 10
    elif any(x in timeline for x in ["3 months", "90 days", "exploring"]):
        score += 5

    # === Project fit scoring (max 25) ===
    project = str(answers.get("project", "")).lower()
    if any(x in project for x in ["agent", "autonomous", "multi-agent", "crewai", "autogen"]):
        score += 25
    elif any(x in project for x in ["mobile app", "ios", "android", "react native", "flutter"]):
        score += 23
    elif any(x in project for x in ["rag", "chat with data", "knowledge base"]):
        score += 22
    elif any(x in project for x in ["saas", "web app", "dashboard", "platform"]):
        score += 20
    elif any(x in project for x in ["automation", "automate", "workflow"]):
        score += 20
    elif any(x in project for x in ["chatbot", "chat bot", "bot"]):
        score += 18
    elif any(x in project for x in ["website", "landing", "web", "frontend"]):
        score += 15
    elif any(x in project for x in ["ai", "ml", "llm", "gpt", "claude"]):
        score += 15
    elif project:
        score += 5

    # === Authority scoring (max 15) ===
    role = str(answers.get("role", "")).lower()
    if any(x in role for x in ["founder", "ceo", "cto", "owner"]):
        score += 15
    elif any(x in role for x in ["vp", "director", "head"]):
        score += 12
    elif any(x in role for x in ["product", "engineering", "tech lead"]):
        score += 10
    elif any(x in role for x in ["manager"]):
        score += 7
    elif role:
        score += 3

    # === Engagement scoring (max 10) ===
    conversation_length = len(lead.get("conversation", []))
    if conversation_length >= 10:
        score += 10
    elif conversation_length >= 6:
        score += 7
    elif conversation_length >= 3:
        score += 4

    return min(score, 100)


def get_lead_tier(score: int) -> str:
    """Convert a score to a lead tier."""
    if score >= 70:
        return "hot"
    elif score >= 40:
        return "warm"
    elif score > 0:
        return "cold"
    return "new"


def update_lead_score(user_id: int) -> dict:
    """Recalculate a lead's score and update their status."""
    lead = get_lead(user_id)
    if not lead:
        return {}

    new_score = calculate_score(lead)
    new_tier = get_lead_tier(new_score)

    updated = update_lead(
        user_id,
        score=new_score,
        status=new_tier if new_score > 0 else lead.get("status", "new"),
    )
    return updated


def get_score_breakdown(lead: dict) -> str:
    """Returns a human-readable score breakdown (for the owner's notification)."""
    score = lead.get("score", 0)
    tier = lead.get("status", "unknown").upper()
    answers = lead.get("qualifying_answers", {})

    lines = [
        f"**Lead Score:** {score}/100 ({tier})",
        f"**Budget:** {answers.get('budget', 'Not provided')}",
        f"**Timeline:** {answers.get('timeline', 'Not provided')}",
        f"**Project:** {answers.get('project', 'Not provided')}",
        f"**Role:** {answers.get('role', 'Not provided')}",
        f"**Messages exchanged:** {len(lead.get('conversation', []))}",
    ]
    return "\n".join(lines)
