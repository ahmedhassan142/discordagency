"""
Configuration loader.
Reads credentials from .env file — NEVER hardcode tokens in source code!
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from the same directory as this script
ENV_PATH = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)


class Config:
    # === Discord ===
    # Get from: https://discord.com/developers/applications -> Bot -> Reset Token
    DISCORD_TOKEN: str = os.getenv("DISCORD_TOKEN", "").strip()

    # Your Discord user ID (so the bot can ping you when a hot lead comes in)
    # Enable Developer Mode in Discord (Settings -> Advanced -> Developer Mode)
# Then right-click your username -> Copy User ID
    OWNER_ID: int = int(os.getenv("OWNER_ID", "0"))

    # === OpenAI ===
    # Get from: https://platform.openai.com/api-keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "").strip()

    # === Groq (FAST & CHEAP alternative to OpenAI) ===
    # Get from: https://console.groq.com/keys
    # Uses OpenAI SDK with custom base_url — drop-in replacement!
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "").strip()
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"

    # AI Model — auto-detects Groq vs OpenAI based on which key is set
    # Groq models: llama-3.3-70b-versatile, llama-3.1-8b-instant, mixtral-8x7b-32768
    # OpenAI models: gpt-4o, gpt-4o-mini, gpt-4-turbo
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "llama-3.3-70b-versatile")

    # === Bot Settings ===
    # Command prefix for text commands (slash commands also work)
    COMMAND_PREFIX: str = os.getenv("COMMAND_PREFIX", "!")

    # Channel where the bot should be active (leave empty for all channels)
    # Use Discord channel ID (right-click channel -> Copy ID)
    LEAD_CHANNEL_ID: int = int(os.getenv("LEAD_CHANNEL_ID", "0"))

    # Emoji that triggers the qualifier when users react
    TRIGGER_EMOJI: str = os.getenv("TRIGGER_EMOJI", "🤖")

    # Your Cal.com / Calendly booking link (leave empty to skip booking feature)
    BOOKING_LINK: str = os.getenv("BOOKING_LINK", "").strip()

    # Lead score threshold (0-100). Leads above this score are "HOT" and ping you.
    HOT_LEAD_THRESHOLD: int = int(os.getenv("HOT_LEAD_THRESHOLD", "70"))

    # === Auto-Promotion Settings ===
    # Channel where bot posts services/promotions automatically
    # 0 = disabled. Set to a channel ID to enable.
    SERVICES_CHANNEL_ID: int = int(os.getenv("SERVICES_CHANNEL_ID", "0"))

    # Channel where bot welcomes new members (0 = use DM only)
    WELCOME_CHANNEL_ID: int = int(os.getenv("WELCOME_CHANNEL_ID", "0"))

    # How often to post promotional content (in hours)
    AUTOPOST_INTERVAL_HOURS: int = int(os.getenv("AUTOPOST_INTERVAL_HOURS", "6"))

    @classmethod
    def has_ai_key(cls) -> bool:
        """Returns True if either OpenAI or Groq key is set."""
        return (
            (cls.OPENAI_API_KEY and cls.OPENAI_API_KEY != "YOUR_OPENAI_API_KEY_HERE")
            or (cls.GROQ_API_KEY and cls.GROQ_API_KEY != "YOUR_GROQ_API_KEY_HERE")
        )

    @classmethod
    def is_demo_mode(cls) -> bool:
        """Returns True if NO AI key is configured (demo mode)."""
        return not cls.has_ai_key()

    @classmethod
    def get_ai_provider(cls) -> str:
        """Returns 'groq', 'openai', or 'demo' based on which key is set."""
        if cls.GROQ_API_KEY and cls.GROQ_API_KEY != "YOUR_GROQ_API_KEY_HERE":
            return "groq"
        if cls.OPENAI_API_KEY and cls.OPENAI_API_KEY != "YOUR_OPENAI_API_KEY_HERE":
            return "openai"
        return "demo"

    @classmethod
    def validate(cls) -> list:
        """Returns a list of missing required config values."""
        missing = []
        if not cls.DISCORD_TOKEN or cls.DISCORD_TOKEN == "YOUR_NEW_DISCORD_TOKEN_HERE":
            missing.append("DISCORD_TOKEN")
        if not cls.OWNER_ID:
            missing.append("OWNER_ID")
        if not cls.has_ai_key():
            missing.append("AI_KEY (Groq or OpenAI — bot will run in DEMO MODE)")
        return missing

    @classmethod
    def has_critical_errors(cls) -> list:
        """Returns only CRITICAL missing values (blocks bot from starting)."""
        critical = []
        if not cls.DISCORD_TOKEN or cls.DISCORD_TOKEN == "YOUR_NEW_DISCORD_TOKEN_HERE":
            critical.append("DISCORD_TOKEN")
        return critical

    @classmethod
    def print_status(cls):
        """Prints a config status report."""
        provider = cls.get_ai_provider()
        print("\n" + "=" * 50)
        print("         BOT CONFIGURATION STATUS")
        print("=" * 50)
        print(f"  Discord Token:    {'✅ Set' if cls.DISCORD_TOKEN and cls.DISCORD_TOKEN != 'YOUR_NEW_DISCORD_TOKEN_HERE' else '❌ MISSING'}")
        print(f"  Owner ID:         {'✅ ' + str(cls.OWNER_ID) if cls.OWNER_ID else '❌ MISSING'}")
        print(f"  AI Provider:      {provider.upper()}")
        print(f"  Groq Key:         {'✅ Set' if cls.GROQ_API_KEY and cls.GROQ_API_KEY != 'YOUR_GROQ_API_KEY_HERE' else '❌ Not set'}")
        print(f"  OpenAI Key:       {'✅ Set' if cls.OPENAI_API_KEY and cls.OPENAI_API_KEY != 'YOUR_OPENAI_API_KEY_HERE' else '❌ Not set'}")
        print(f"  AI Model:         {cls.OPENAI_MODEL}")
        print(f"  Booking Link:     {'✅ Set' if cls.BOOKING_LINK else '⚠️  Not set (optional)'}")
        print(f"  Hot Threshold:    {cls.HOT_LEAD_THRESHOLD}")
        print(f"  Services Channel: {'✅ ' + str(cls.SERVICES_CHANNEL_ID) if cls.SERVICES_CHANNEL_ID else '⚠️  Not set (auto-post disabled)'}")
        print(f"  Welcome Channel:  {'✅ ' + str(cls.WELCOME_CHANNEL_ID) if cls.WELCOME_CHANNEL_ID else '⚠️  Not set (DM only)'}")
        print(f"  Autopost Interval:{cls.AUTOPOST_INTERVAL_HOURS} hours")
        print("=" * 50 + "\n")
