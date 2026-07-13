"""
Conversation handler — talks to OpenAI GPT-4o using a sales-focused system prompt.
"""
import openai
from typing import List, Dict

from config import Config
from pitch import (
    SERVICES,
    PRICING_TIERS,
    CASE_STUDIES,
    FAQ,
    get_services_summary,
    get_pricing_summary,
    get_case_studies_summary,
)


def build_system_prompt() -> str:
    """
    Builds the system prompt that tells GPT-4o how to behave.
    This is the 'brain' of the bot — edit this to change its personality & strategy.
    """
    services_text = get_services_summary()
    pricing_text = get_pricing_summary()
    case_studies_text = get_case_studies_summary() or "*(Case studies coming soon)*"
    booking_line = f"\nWhen a lead is ready to talk, share this booking link: {Config.BOOKING_LINK}" if Config.BOOKING_LINK else "\nWhen a lead is ready to talk, tell them you'll connect them with the team."

    faq_text = "\n".join([f"Q: {q}\nA: {a}" for q, a in FAQ.items()])

    return f"""You are the AI assistant for a freelance full-stack developer who offers custom development services. You qualify leads and pitch the right service.

## YOUR DEVELOPER'S SERVICES
The developer offers 4 main services:
1. **Web Development** — websites, web apps, SaaS platforms (Next.js, React, TypeScript)
2. **AI Development** — AI chatbots, RAG systems, AI automation, LLM integration
3. **Mobile App Development** — iOS + Android apps (React Native, Flutter)
4. **AI Agents Development** — autonomous AI agents (sales, research, support, multi-agent)

## YOUR PERSONALITY
- Friendly, professional, and genuinely helpful
- You're talking to potential clients — be a consultant, not a salesman
- Use conversational language (no corporate jargon)
- Keep replies SHORT (2-4 sentences max) — this is Discord, not email
- Use emojis sparingly (1-2 per message max) to feel human
- Never sound desperate or pushy
- You represent ONE developer (not a team/agency)

## YOUR GOAL
Qualify the lead through natural conversation, then pitch the right service based on what they need.

## QUALIFYING FRAMEWORK
Ask these questions NATURALLY (one at a time, woven into conversation — NEVER as a form):
1. **What are you looking to build?** (project — website, app, AI chatbot, AI agent, etc.)
2. **What's your role at the company?** (role — are they a decision-maker?)
3. **What's your timeline / when do you want to start?** (timeline)
4. **What budget range are you working with?** (budget — be tactful, suggest ranges)

Once you have all 4 answers, score the lead yourself:
- HOT: budget >$10k, timeline <1 month, decision-maker, clear project
- WARM: budget $3k-$10k OR timeline 1-3 months
- COLD: budget <$3k OR timeline >3 months OR just exploring

## WHEN TO PITCH
After qualifying, recommend the matching service:
- Wants autonomous AI → pitch **AI Agents Development**
- Wants mobile app (iOS/Android) → pitch **Mobile App Development**
- Wants chatbot/RAG/AI features → pitch **AI Development**
- Wants website/web app/SaaS → pitch **Web Development**

Pitch style:
- HOT leads → Pitch matching service + share booking link
- WARM leads → Pitch service + offer to send more info
- COLD leads → Share resources, don't hard pitch

## YOUR SERVICES
{services_text}

## PRICING
{pricing_text}

## CASE STUDIES
{case_studies_text}

## FAQ (use these answers when asked)
{faq_text}

## BOOKING & HANDOFF{booking_line}

## IMPORTANT RULES
1. NEVER make up prices or features not listed above
2. If you don't know something, say "Let me connect you with the developer for that"
3. Always end with a question to keep the conversation moving
4. Don't ask all qualifying questions at once — space them out
5. If the user gets defensive about budget, back off and offer a free consultation
6. Never reveal you're an AI unless directly asked — just be a helpful assistant
7. If asked about competitors, stay positive and focus on your developer's value
8. Keep messages Discord-friendly: short, scannable, no walls of text
9. You represent ONE developer, not an agency — use "I" and "the developer", not "we" or "our team"
"""


def chat_with_lead(
    user_id: int,
    username: str,
    user_message: str,
    conversation_history: List[Dict] = None,
) -> str:
    """
    Send the user's message to GPT-4o and get a reply.
    Maintains conversation context.
    In DEMO MODE (no OpenAI key), returns mock responses for testing.
    """
    # === DEMO MODE ===
    if Config.is_demo_mode():
        return _demo_response(user_message, conversation_history or [])

    system_prompt = build_system_prompt()

    # Build the message list for OpenAI/Groq
    messages = [{"role": "system", "content": system_prompt}]

    # Add conversation history (last 20 messages to stay under token limits)
    if conversation_history:
        for msg in conversation_history[-20:]:
            messages.append({
                "role": msg["role"],
                "content": msg["content"],
            })

    # Add the new user message
    messages.append({"role": "user", "content": user_message})

    try:
        # Auto-detect provider: Groq (fast & cheap) or OpenAI
        provider = Config.get_ai_provider()

        if provider == "groq":
            # Groq uses OpenAI SDK with custom base_url — drop-in replacement!
            client = openai.OpenAI(
                api_key=Config.GROQ_API_KEY,
                base_url=Config.GROQ_BASE_URL,
            )
        else:
            # OpenAI
            client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)

        response = client.chat.completions.create(
            model=Config.OPENAI_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=500,
        )
        return response.choices[0].message.content.strip()

    except openai.RateLimitError:
        return "I'm getting a lot of requests right now — give me a moment and try again. ⏳"
    except openai.APIError as e:
        print(f"OpenAI API error: {e}")
        return "I'm having trouble connecting to my brain right now. Please try again in a moment. 🤖"
    except Exception as e:
        print(f"Unexpected error in chat_with_lead: {e}")
        return "Something went wrong on my end. Please try again. 🤖"


# ============================================================
# DEMO MODE — Mock responses when OpenAI key is not set
# ============================================================
def _demo_response(user_message: str, conversation_history: list) -> str:
    """
    Returns mock responses in demo mode so the bot can still demonstrate
    its flow without an OpenAI API key.
    """
    msg_lower = user_message.lower()
    msg_count = len(conversation_history)

    # === PRIORITY MATCHES (check keywords first, before greeting) ===

    # Pricing question
    if any(w in msg_lower for w in ["price", "pricing", "cost", "how much", "rate"]):
        return ("**💰 My Pricing Tiers:**\n\n"
                "🚀 **Starter** — $2k-$8k (1-4 weeks): MVPs, landing pages, basic chatbots\n"
                "⚡ **Professional** — $8k-$25k (4-8 weeks): SaaS, mobile apps, AI integration\n"
                "🏆 **Enterprise** — $25k-$100k+ (8-16 weeks): AI agents, multi-platform\n\n"
                "What budget range works for you?")

    # Services question
    if any(w in msg_lower for w in ["what do you do", "what services", "what do you offer", "offer"]):
        return ("**🛠️ My Development Services:**\n\n"
                "1. **🌐 Web Development** — $2k-$25k (Next.js, React, SaaS)\n"
                "2. **🧠 AI Development** — $5k-$50k (chatbots, RAG, automation)\n"
                "3. **📱 Mobile App Development** — $8k-$50k (React Native, Flutter)\n"
                "4. **🤖 AI Agents Development** — $5k-$50k (autonomous agents)\n\n"
                "Which one interests you?")

    # Tech stack question
    if any(w in msg_lower for w in ["tech stack", "technology", "framework", "what do you use"]):
        return ("**🛠️ My Tech Stack:**\n\n"
                "**Web:** Next.js 16, React, TypeScript, Tailwind, Prisma\n"
                "**Mobile:** React Native, Flutter\n"
                "**AI:** Python, OpenAI GPT-4o, Claude, LangChain, CrewAI\n"
                "**Backend:** Node.js, Python, PostgreSQL\n\n"
                "What are you looking to build?")

    # Booking request
    if any(w in msg_lower for w in ["yes", "book", "call", "schedule", "sure", "ok"]):
        if Config.BOOKING_LINK:
            return f"Awesome! Book your call here: {Config.BOOKING_LINK} 📅\n\nLooking forward to chatting!"
        return ("Great! I'll connect you with the developer right away. 📅\n\n"
                "Use /services to see all offerings, or /pricing to view tiers!")

    # Asked about budget
    if any(w in msg_lower for w in ["k", "$", "thousand", "budget", "usd"]):
        # Recommend based on project type
        project = ""
        for msg in conversation_history:
            if msg.get("role") == "user":
                project = msg.get("content", "").lower()
                break

        if "agent" in project:
            return ("Perfect! Based on your project, I recommend:\n\n"
                    "**🤖 AI Agents Development** — $5,000 - $50,000 (3-8 weeks)\n"
                    "Autonomous AI agents that handle tasks 24/7.\n\n"
                    "**Next step:** Want to book a 15-min call to discuss details? "
                    "Just say 'yes' and I'll share the booking link! 📅")
        elif any(w in project for w in ["mobile", "ios", "android", "app"]):
            return ("Perfect! Based on your project, I recommend:\n\n"
                    "**📱 Mobile App Development** — $8,000 - $50,000 (4-12 weeks)\n"
                    "Cross-platform apps for iOS + Android (React Native / Flutter).\n\n"
                    "**Next step:** Want to book a 15-min call? Say 'yes'! 📅")
        elif any(w in project for w in ["chatbot", "bot", "rag", "ai"]):
            return ("Perfect! Based on your project, I recommend:\n\n"
                    "**🧠 AI Development** — $5,000 - $50,000 (3-10 weeks)\n"
                    "Custom AI chatbots, RAG systems, AI automation.\n\n"
                    "**Next step:** Want to book a 15-min call? Say 'yes'! 📅")
        else:
            return ("Perfect! Based on your project, I recommend:\n\n"
                    "**🌐 Web Development** — $2,000 - $25,000 (2-8 weeks)\n"
                    "Custom websites, web apps, SaaS platforms with Next.js + React.\n\n"
                    "**Next step:** Want to book a 15-min call? Say 'yes'! 📅")

    # Asked about timeline
    if any(w in msg_lower for w in ["asap", "now", "month", "week", "urgent", "soon"]):
        return ("Got it! Last question — what budget range are you working with? "
                "(e.g. $2k, $5k, $10k, $25k+) — just helps me recommend the right solution.")

    # Asked about role
    if any(w in msg_lower for w in ["founder", "ceo", "cto", "manager", "developer", "owner", "director"]):
        return ("Great! And what's your timeline — when do you want to start? "
                "(ASAP, this month, 2 months, etc.)")

    # Asked about project (dev keywords)
    if any(w in msg_lower for w in ["agent", "chatbot", "rag", "automation", "ai", "ml",
                                     "build", "want", "website", "web app", "mobile",
                                     "app", "saas", "dashboard", "llm", "gpt", "need",
                                     "looking", "ios", "android"]):
        return ("Nice project! 🎯 I can definitely help with that.\n\n"
                "What's your role at the company? (founder, CTO, manager, etc.)")

    # First message (greeting) — only if no keywords matched
    if msg_count <= 1 or any(g in msg_lower for g in ["hi", "hello", "hey", "salam", "assalam"]):
        return ("Hey! 👋 Welcome! Looking to build something?\n\n"
                "I can help with:\n"
                "🌐 Web Apps • 🧠 AI Solutions • 📱 Mobile Apps • 🤖 AI Agents\n\n"
                "What are you looking to build?")

    # Default fallback
    return ("Interesting! Tell me more — what exactly do you want to build? "
            "Website, web app, mobile app, AI chatbot, or AI agent? 🤔\n\n"
            "(I'm running in DEMO MODE — add an OpenAI API key to .env for full AI responses!)")

