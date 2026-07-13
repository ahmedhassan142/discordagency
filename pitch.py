"""
Pitch content — YOUR developer services, pricing, and case studies.
Edit this file to customize what the bot says about your business.
"""

# === YOUR DEVELOPMENT SERVICES ===
SERVICES = {
    "web_dev": {
        "name": "Web Development",
        "description": "Custom websites, web apps, dashboards, e-commerce, and SaaS platforms built with Next.js, React, TypeScript, and modern stacks.",
        "price_range": "$2,000 - $25,000",
        "timeline": "2-8 weeks",
        "examples": [
            "SaaS web app with auth, billing, and admin dashboard",
            "E-commerce store with Stripe checkout and inventory",
            "Company website with CMS and SEO optimization",
            "Internal admin dashboard with real-time data",
        ],
    },
    "ai_dev": {
        "name": "AI Development",
        "description": "Custom AI integrations — GPT-4o/Claude chatbots, RAG systems, AI automation, LLM fine-tuning, and AI-powered features for your app.",
        "price_range": "$5,000 - $50,000",
        "timeline": "3-10 weeks",
        "examples": [
            "AI chatbot for customer support (web + WhatsApp + Slack)",
            "RAG system — let users chat with your docs/data",
            "AI content generation pipeline (blogs, emails, social)",
            "AI-powered search and recommendations",
        ],
    },
    "mobile_dev": {
        "name": "Mobile App Development",
        "description": "Cross-platform mobile apps for iOS and Android using React Native or Flutter — single codebase, native performance.",
        "price_range": "$8,000 - $50,000",
        "timeline": "4-12 weeks",
        "examples": [
            "Cross-platform mobile app (iOS + Android)",
            "Mobile app with backend API + auth + push notifications",
            "AI-powered mobile app (chatbot, vision, voice)",
            "MVP mobile app for startup launch",
        ],
    },
    "ai_agents": {
        "name": "AI Agents Development",
        "description": "Autonomous AI agents that handle tasks 24/7 — sales outreach, research, data entry, customer support, multi-agent systems.",
        "price_range": "$5,000 - $50,000",
        "timeline": "3-8 weeks",
        "examples": [
            "AI sales agent that researches prospects + books meetings",
            "Multi-agent system (researcher + writer + reviewer)",
            "Customer support agent with human handoff",
            "Autonomous research agent that compiles daily reports",
        ],
    },
}


# === CASE STUDIES / PORTFOLIO ===
# Replace these with your real projects. If you don't have any yet,
# the bot will skip this section automatically.
CASE_STUDIES = [
    # EDIT THESE — replace with your real work
    # {
    #     "client": "SaaS Startup",
    #     "project": "Web App Development",
    #     "what_we_built": "Full SaaS platform with Next.js + Prisma + Stripe billing",
    #     "result": "Launched in 6 weeks, 500+ users in first month",
    # },
]


# === PRICING TIERS ===
PRICING_TIERS = [
    {
        "name": "🚀 Starter",
        "price": "$2,000 - $8,000",
        "timeline": "1-4 weeks",
        "best_for": "MVPs, landing pages, simple web apps, basic chatbots",
        "includes": [
            "1 web app or AI chatbot",
            "Modern stack (Next.js / React / Python)",
            "Responsive design + basic SEO",
            "30 days post-launch support",
        ],
    },
    {
        "name": "⚡ Professional",
        "price": "$8,000 - $25,000",
        "timeline": "4-8 weeks",
        "best_for": "SaaS platforms, mobile apps, RAG systems, AI integrations",
        "includes": [
            "Full-stack web or mobile app",
            "AI integration (GPT-4o / Claude / RAG)",
            "Auth, payments, admin dashboard",
            "API design + database",
            "90 days support",
        ],
    },
    {
        "name": "🏆 Enterprise",
        "price": "$25,000 - $100,000+",
        "timeline": "8-16 weeks",
        "best_for": "Custom AI agents, multi-agent systems, enterprise platforms",
        "includes": [
            "Custom AI agent(s) with complex workflows",
            "Multi-platform (web + mobile + API)",
            "Enterprise security + scalability",
            "Team training + documentation",
            "Dedicated support engineer + 1 year SLA",
        ],
    },
]


# === FAQ ===
FAQ = {
    "How long does a project take?": "Most projects take 2-12 weeks depending on scope. MVPs can launch in 1-2 weeks, full platforms take 6-12 weeks.",
    "What tech stack do you use?": "Web: Next.js 16, React, TypeScript, Tailwind, Prisma. Mobile: React Native / Flutter. AI: Python, OpenAI GPT-4o, Claude, LangChain. Backend: Node.js, Python, PostgreSQL.",
    "Do you work with startups?": "Yes! I offer startup-friendly pricing and can discuss equity/revenue share for early-stage companies.",
    "Do you sign NDAs?": "Absolutely. I sign NDAs before any technical discussion.",
    "What's your payment structure?": "Typically 50% upfront, 50% on delivery. For larger projects, milestone-based payments work great.",
    "Do you provide ongoing support?": "Yes — all packages include 30-90 days support. I also offer monthly retainer plans for maintenance.",
    "Can you work with my existing codebase?": "Yes. I work with existing codebases in JavaScript, TypeScript, Python, React, Next.js, Node.js, and most modern stacks.",
    "Do you do mobile apps?": "Yes — I build cross-platform mobile apps (iOS + Android) using React Native or Flutter. Single codebase, native performance.",
    "Can you build AI agents?": "Yes — that's my specialty. I build autonomous AI agents using GPT-4o, Claude, LangChain, CrewAI, AutoGen, and custom multi-agent systems.",
    "Where are you based?": "I'm a remote developer, working with clients globally across US, EU, and APAC timezones.",
    "Can you integrate AI into my existing app?": "Yes — I can add AI chatbots, RAG systems, AI search, content generation, or custom AI features to your existing web or mobile app.",
}


def get_services_summary() -> str:
    """Returns a formatted summary of all services."""
    lines = ["**🛠️ My Development Services:**\n"]
    for key, service in SERVICES.items():
        lines.append(f"**{service['name']}** — {service['price_range']} ({service['timeline']})")
        lines.append(f"  {service['description']}\n")
    return "\n".join(lines)


def get_pricing_summary() -> str:
    """Returns a formatted summary of all pricing tiers."""
    lines = ["**💰 Pricing Tiers:**\n"]
    for tier in PRICING_TIERS:
        lines.append(f"**{tier['name']}** — {tier['price']} ({tier['timeline']})")
        lines.append(f"  *Best for: {tier['best_for']}*")
        lines.append("  Includes:")
        for item in tier["includes"]:
            lines.append(f"    ✅ {item}")
        lines.append("")
    return "\n".join(lines)


def get_case_studies_summary() -> str:
    """Returns a formatted summary of case studies. Empty if none."""
    if not CASE_STUDIES:
        return ""
    lines = ["**📊 Case Studies:**\n"]
    for i, cs in enumerate(CASE_STUDIES, 1):
        lines.append(f"**{i}. {cs['project']}** ({cs['client']})")
        lines.append(f"  Built: {cs['what_we_built']}")
        lines.append(f"  Result: {cs['result']}\n")
    return "\n".join(lines)


# ============================================================
# PROMOTIONAL MESSAGES — Auto-posted in your server
# ============================================================
# These are rotated automatically by the bot every few hours.
# Edit these to match your style and offerings.

PROMOTIONAL_MESSAGES = [
    {
        "title": "🌐 Web Development Services",
        "color": "blue",
        "content": (
            "**Looking for a custom web app or SaaS platform?**\n\n"
            "I build modern web applications with:\n"
            "✅ Next.js 16 + React + TypeScript\n"
            "✅ Tailwind CSS + Prisma ORM\n"
            "✅ Auth, payments, dashboards\n"
            "✅ SEO-optimized & responsive\n\n"
            "**Starting at $2,000** — MVP in 2 weeks!\n\n"
            "💬 DM me or react with 🤖 to start a free consult!"
        ),
    },
    {
        "title": "🧠 AI Development Services",
        "color": "purple",
        "content": (
            "**Want AI in your app or business?**\n\n"
            "I build custom AI solutions:\n"
            "✅ AI chatbots (web + WhatsApp + Slack)\n"
            "✅ RAG systems (chat with your data)\n"
            "✅ AI automation (save 10-40 hrs/week)\n"
            "✅ LLM integration (GPT-4o, Claude, Llama)\n\n"
            "**Starting at $5,000** — Launch in 3 weeks!\n\n"
            "💬 DM me or react with 🤖 to discuss your project!"
        ),
    },
    {
        "title": "📱 Mobile App Development",
        "color": "green",
        "content": (
            "**Need a mobile app for iOS + Android?**\n\n"
            "I build cross-platform mobile apps:\n"
            "✅ React Native / Flutter\n"
            "✅ Single codebase, native performance\n"
            "✅ Auth, push notifications, APIs\n"
            "✅ App Store + Play Store deployment\n\n"
            "**Starting at $8,000** — Launch in 4-6 weeks!\n\n"
            "💬 DM me or react with 🤖 to get started!"
        ),
    },
    {
        "title": "🤖 AI Agents Development",
        "color": "orange",
        "content": (
            "**Want autonomous AI agents working 24/7?**\n\n"
            "I build custom AI agents:\n"
            "✅ Sales outreach agents (book meetings auto)\n"
            "✅ Research agents (daily reports)\n"
            "✅ Support agents (80% ticket resolution)\n"
            "✅ Multi-agent systems (CrewAI, AutoGen)\n\n"
            "**Starting at $5,000** — Deploy in 3 weeks!\n\n"
            "💬 DM me or react with 🤖 to see a demo!"
        ),
    },
    {
        "title": "💡 Free AI Consultation",
        "color": "gold",
        "content": (
            "**Not sure what you need? Get a FREE 15-min consult!**\n\n"
            "I'll help you figure out:\n"
            "🔍 What AI/web/mobile solution fits your problem\n"
            "💰 Realistic budget and timeline\n"
            "🚀 MVP scope and roadmap\n"
            "⚙️ Tech stack recommendations\n\n"
            "No pressure, no sales pitch — just honest advice.\n\n"
            "💬 DM me or react with 🤖 to book your free call!"
        ),
    },
    {
        "title": "⚡ Why Work With Me?",
        "color": "blurple",
        "content": (
            "**Here's what you get when we work together:**\n\n"
            "🚀 **Fast delivery** — MVPs in 1-2 weeks\n"
            "💰 **Transparent pricing** — No hidden costs\n"
            "🔧 **Modern tech** — Next.js, React, Python, AI\n"
            "📞 **Direct communication** — Talk to me directly\n"
            "🛡️ **30-90 days support** — Free post-launch support\n"
            "🌍 **Global** — Work with clients in US, EU, APAC\n\n"
            "💬 DM me to discuss your project!"
        ),
    },
]


def get_promotional_message(index: int = None) -> dict:
    """Returns a promotional message dict. Rotates if no index given."""
    import random
    if index is not None and 0 <= index < len(PROMOTIONAL_MESSAGES):
        return PROMOTIONAL_MESSAGES[index]
    return random.choice(PROMOTIONAL_MESSAGES)
