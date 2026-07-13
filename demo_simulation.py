"""
Demo simulation — shows how the bot will respond to a lead conversation.
No Discord token needed — this just demonstrates the conversation flow + scoring.
"""
import sys
import os

# Add the bot folder to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from conversation import chat_with_lead
from leads import get_or_create_lead, add_message_to_lead, update_lead, get_lead_stats, get_all_leads, reset_lead
from qualifier import update_lead_score, get_score_breakdown, calculate_score
from config import Config

# Reset any existing test data
import json
from leads import LEADS_FILE
if LEADS_FILE.exists():
    LEADS_FILE.unlink()

print("=" * 70)
print("  🎭 DEMO MODE: Simulating a Lead Conversation")
print("=" * 70)
print()
print("  Bot is running in DEMO MODE (no OpenAI key needed)")
print("  This shows how the bot will respond to a real Discord user")
print()
print("=" * 70)

# Simulated lead
TEST_USER_ID = 123456789
TEST_USERNAME = "alex_founder"

# Simulated conversation (what the user would type)
simulated_messages = [
    "Hi, I want to build an AI agent for my sales team",
    "I'm the founder and CEO of a SaaS startup",
    "ASAP — this month if possible",
    "Around $15k budget",
    "Yes, I'd love to book a call",
]

# Get or create the lead
lead = get_or_create_lead(TEST_USER_ID, TEST_USERNAME)
update_lead(TEST_USER_ID, status="qualifying")

print(f"\n👤 Simulated User: {TEST_USERNAME}")
print(f"🆔 User ID: {TEST_USER_ID}")
print()

# Run through the conversation
for i, user_msg in enumerate(simulated_messages, 1):
    print(f"\n{'─' * 70}")
    print(f"👤 USER (message {i}): {user_msg}")
    print(f"{'─' * 70}")

    # Save user message
    add_message_to_lead(TEST_USER_ID, "user", user_msg)

    # Get bot response (DEMO MODE — uses mock responses)
    bot_response = chat_with_lead(
        TEST_USER_ID,
        TEST_USERNAME,
        user_msg,
        lead.get("conversation", []),
    )

    # Save bot response
    add_message_to_lead(TEST_USER_ID, "assistant", bot_response)

    # Extract qualifying info (keyword-based)
    msg_lower = user_msg.lower()
    answers = lead.get("qualifying_answers", {})

    # Detect role
    if "founder" in msg_lower or "ceo" in msg_lower or "cto" in msg_lower:
        if "role" not in answers:
            answers["role"] = user_msg
    # Detect timeline
    if any(w in msg_lower for w in ["asap", "now", "month", "week", "urgent"]):
        if "timeline" not in answers:
            answers["timeline"] = user_msg
    # Detect budget
    if any(w in msg_lower for w in ["$", "k", "thousand", "budget"]):
        if "budget" not in answers:
            answers["budget"] = user_msg
    # Detect project
    if any(w in msg_lower for w in ["agent", "chatbot", "rag", "automation", "ai"]):
        if "project" not in answers:
            answers["project"] = user_msg

    update_lead(TEST_USER_ID, qualifying_answers=answers)

    # Recalculate score
    lead = update_lead_score(TEST_USER_ID)
    score = lead.get("score", 0)
    tier = lead.get("status", "new").upper()

    print(f"\n🤖 BOT: {bot_response}")
    print(f"\n📊 Current Score: {score}/100 | Tier: {tier}")
    print(f"📝 Conversation length: {len(lead.get('conversation', []))} messages")

    # Simulate thinking time
    import time
    time.sleep(0.5)

# Final summary
print(f"\n\n{'=' * 70}")
print(f"  📊 FINAL LEAD REPORT")
print(f"{'=' * 70}")

lead = get_all_leads().get(str(TEST_USER_ID), {})
print(f"\n👤 User: {lead.get('username', 'N/A')}")
print(f"📊 Final Score: {lead.get('score', 0)}/100")
print(f"🏷️  Tier: {lead.get('status', 'N/A').upper()}")
print(f"💬 Messages exchanged: {len(lead.get('conversation', []))}")
print()
print(f"📝 Qualifying Info:")
for k, v in lead.get("qualifying_answers", {}).items():
    print(f"   • {k.title()}: {v[:80]}")

print()
print(f"{'=' * 70}")
print(f"  📈 LEAD DATABASE STATS")
print(f"{'=' * 70}")
stats = get_lead_stats()
for k, v in stats.items():
    label = k.title()
    if k == "hot":
        label = "🔥 Hot"
    elif k == "warm":
        label = "🌡️  Warm"
    elif k == "cold":
        label = "❄️  Cold"
    print(f"  {label}: {v}")

print()
print(f"{'=' * 70}")
print(f"  🔥 HOT LEAD ALERT (would be sent to owner)")
print(f"{'=' * 70}")
if lead.get("status") == "hot":
    print(get_score_breakdown(lead))
    print()
    print(f"📱 In real mode, bot would DM the owner (you) with this info!")
else:
    print(f"Lead is not hot yet — score is {lead.get('score', 0)}/100 (need 70+)")

# Cleanup
if LEADS_FILE.exists():
    LEADS_FILE.unlink()

print()
print(f"{'=' * 70}")
print(f"  ✅ DEMO COMPLETE!")
print(f"{'=' * 70}")
print()
print("To run the real bot:")
print("  1. Enable Privileged Intents in Discord Developer Portal")
print("  2. Set OWNER_ID in .env")
print("  3. (Optional) Add OPENAI_API_KEY for full AI responses")
print("  4. Run: python bot.py")
