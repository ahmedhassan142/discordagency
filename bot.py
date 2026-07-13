"""
Main Discord Bot — AI Sales Concierge
=====================================
A lead generation + qualification bot that:
1. Welcomes new server members
2. Qualifies leads via AI conversation (GPT-4o)
3. Pitches services based on lead's needs
4. Scores leads (hot/warm/cold)
5. Pings the owner when a hot lead is ready
6. Saves all leads to leads.json
7. Responds to slash commands and emoji reactions

Run: python bot.py
"""
import asyncio
import logging

import discord
from discord import app_commands
from discord.ext import commands

from config import Config
from conversation import chat_with_lead
from leads import (
    get_or_create_lead,
    add_message_to_lead,
    get_lead,
    update_lead,
    get_lead_stats,
    get_hot_leads,
    reset_lead,
)
from qualifier import update_lead_score, get_score_breakdown, calculate_score, get_lead_tier
from pitch import get_services_summary, get_pricing_summary, get_case_studies_summary, get_promotional_message, PROMOTIONAL_MESSAGES

# === Logging setup ===
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("sales-bot")

# === Bot setup ===
# Try to enable intents — bot will start even if they're not enabled in Developer Portal,
# but some features (welcome messages, reading message content) won't work until enabled.
intents = discord.Intents.default()
intents.message_content = True  # Required to read messages (enable in Developer Portal!)
intents.members = True          # Required to welcome new members (enable in Developer Portal!)
intents.reactions = True        # Required for emoji triggers
# Don't set presence — it's the most commonly blocked intent

bot = commands.Bot(command_prefix=Config.COMMAND_PREFIX, intents=intents, help_command=None)


# ====================================================================
# EVENT: Bot Ready
# ====================================================================
@bot.event
async def on_ready():
    """Called when the bot is online."""
    print("\n" + "=" * 60)
    print(f"  🤖 {bot.user.name} is ONLINE!")
    print(f"  Bot ID: {bot.user.id}")
    print(f"  Connected to {len(bot.guilds)} server(s):")
    for guild in bot.guilds:
        print(f"    - {guild.name} (id: {guild.id})")
    print("=" * 60)

    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        print(f"  ✅ Synced {len(synced)} slash commands")
    except Exception as e:
        print(f"  ❌ Failed to sync commands: {e}")

    print("=" * 60 + "\n")

    # Set bot status
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="for new leads 🎯"
        )
    )

    # Start auto-promotion background task
    if Config.SERVICES_CHANNEL_ID:
        bot.loop.create_task(_autopost_services())
        print(f"  ✅ Auto-promotion ENABLED — posting every {Config.AUTOPOST_INTERVAL_HOURS}h")
    else:
        print("  ⚠️  Auto-promotion DISABLED — set SERVICES_CHANNEL_ID in .env to enable")


# ====================================================================
# BACKGROUND TASK: Auto-post promotional services
# ====================================================================
async def _autopost_services():
    """Posts a promotional message in the services channel every X hours."""
    await bot.wait_until_ready()
    channel = bot.get_channel(Config.SERVICES_CHANNEL_ID)

    if not channel:
        log.error(f"Services channel {Config.SERVICES_CHANNEL_ID} not found!")
        return

    interval_seconds = Config.AUTOPOST_INTERVAL_HOURS * 3600
    msg_index = 0  # Rotate through messages

    while not bot.is_closed():
        try:
            # Get next promotional message (rotating)
            promo = PROMOTIONAL_MESSAGES[msg_index % len(PROMOTIONAL_MESSAGES)]
            msg_index += 1

            # Build embed
            color_map = {
                "blue": discord.Color.blue(),
                "purple": discord.Color.purple(),
                "green": discord.Color.green(),
                "orange": discord.Color.orange(),
                "gold": discord.Color.gold(),
                "blurple": discord.Color.blurple(),
                "red": discord.Color.red(),
            }
            color = color_map.get(promo.get("color", "blue"), discord.Color.blue())

            embed = discord.Embed(
                title=promo["title"],
                description=promo["content"],
                color=color,
            )
            embed.set_footer(text="React with 🤖 for a free consult • DM for custom quote")
            embed.timestamp = discord.utils.utcnow()

            await channel.send(embed=embed)
            log.info(f"Auto-posted promotional message: {promo['title']}")

        except Exception as e:
            log.error(f"Error in autopost: {e}")

        # Wait for the interval
        await asyncio.sleep(interval_seconds)


# ====================================================================
# EVENT: New Member Joins Server
# ====================================================================
@bot.event
async def on_member_join(member):
    """Welcome new members and start the lead qualification flow."""
    log.info(f"New member joined: {member.name} in {member.guild.name}")

    lead = get_or_create_lead(member.id, member.name)
    update_lead(member.id, status="qualifying", stage="intro")

    # Welcome message via DM
    welcome_msg = (
        f"Hey {member.mention}! 👋 Welcome to **{member.guild.name}**!\n\n"
        f"Looking to build something? I can help with:\n"
        f"🌐 Web Apps • 🧠 AI Solutions • 📱 Mobile Apps • 🤖 AI Agents\n\n"
        f"**Quick question:** What are you looking to build?"
    )

    # Post welcome in welcome channel (if set)
    if Config.WELCOME_CHANNEL_ID:
        try:
            welcome_channel = bot.get_channel(Config.WELCOME_CHANNEL_ID)
            if welcome_channel:
                public_welcome = (
                    f"👋 Welcome {member.mention} to **{member.guild.name}**!\n\n"
                    f"Looking to build something? You're in the right place.\n\n"
                    f"🌐 Web Apps • 🧠 AI Solutions • 📱 Mobile Apps • 🤖 AI Agents\n\n"
                    f"💬 **DM me** or **react with 🤖** anywhere to start a free consult!"
                )
                await welcome_channel.send(public_welcome)
        except Exception as e:
            log.error(f"Could not post in welcome channel: {e}")

    try:
        await member.send(welcome_msg)
        add_message_to_lead(member.id, "assistant", welcome_msg)
    except discord.Forbidden:
        # User has DMs closed — post in the lead channel instead
        log.info(f"Cannot DM {member.name} — DMs are closed")
        if Config.LEAD_CHANNEL_ID:
            channel = bot.get_channel(Config.LEAD_CHANNEL_ID)
            if channel:
                await channel.send(f"{member.mention} {welcome_msg}")
                add_message_to_lead(member.id, "assistant", welcome_msg)


# ====================================================================
# EVENT: Message Received (DMs or mentions)
# ====================================================================
@bot.event
async def on_message(message):
    """Handle incoming messages — DMs, mentions, and helpful mode in partner servers."""
    # Ignore our own messages
    if message.author == bot.user:
        return

    # Ignore other bots
    if message.author.bot:
        return

    is_dm = not message.guild  # DMs don't have a guild
    is_mention = bot.user.mentioned_in(message) if not is_dm else False
    in_lead_channel = (
        Config.LEAD_CHANNEL_ID
        and message.channel.id == Config.LEAD_CHANNEL_ID
    )

    # === HELPFUL MODE in partner servers ===
    # In partner servers, bot answers AI/dev questions and softly invites to main server
    is_partner = False
    if message.guild and not is_dm:
        is_partner = Config.is_partner_server(message.guild.id)

    # Check if message contains AI/dev keywords (for helpful mode)
    helpful_keywords = ["ai", "machine learning", "ml", "llm", "gpt", "chatbot", "agent",
                       "rag", "langchain", "next.js", "react", "python", "api", "automation",
                       "openai", "claude", "embedding", "vector", "fine-tune", "fine tune"]
    msg_lower = message.content.lower()
    has_helpful_keyword = any(kw in msg_lower for kw in helpful_keywords)

    # In partner servers: respond to mentions OR messages with AI/dev keywords
    if is_partner and not is_mention and not in_lead_channel:
        if not has_helpful_keyword:
            return  # Don't respond to random chatter
        # Bot will give helpful answer + soft invite
    elif not (is_dm or is_mention or in_lead_channel):
        return  # In main server, only respond to DMs, mentions, or lead channel

    user_message = message.content
    # Remove the bot mention from the message
    if is_mention:
        user_message = user_message.replace(f"<@{bot.user.id}>", "").strip()
        user_message = user_message.replace(f"<@!{bot.user.id}>", "").strip()

    if not user_message:
        return

    log.info(f"Message from {message.author.name} (server: {message.guild.name if message.guild else 'DM'}): {user_message[:50]}...")

    # Get or create the lead record
    lead = get_or_create_lead(message.author.id, message.author.name)
    update_lead(message.author.id, status="qualifying")

    # Save the user's message to conversation history
    add_message_to_lead(message.author.id, "user", user_message)

    # Show "typing..." indicator while GPT thinks
    async with message.channel.typing():
        try:
            # Get the AI response
            response = await asyncio.to_thread(
                chat_with_lead,
                message.author.id,
                message.author.name,
                user_message,
                lead.get("conversation", []),
            )

            # === Soft invite in partner servers ===
            if is_partner and Config.MAIN_SERVER_INVITE and not is_dm:
                # Add soft invite at the end (not spammy, just helpful)
                response += f"\n\n💬 *Want more help? Join our dev community: {Config.MAIN_SERVER_INVITE}*"

        except Exception as e:
            log.error(f"Error getting AI response: {e}")
            response = "I'm having trouble right now. Please try again in a moment. 🤖"

    # Save the bot's response
    add_message_to_lead(message.author.id, "assistant", response)

    # Try to extract qualifying info from the conversation
    await _extract_qualifying_info(message.author.id, user_message, lead.get("conversation", []))

    # Recalculate the lead's score
    lead = update_lead_score(message.author.id)
    score = lead.get("score", 0)
    tier = lead.get("status", "new")

    log.info(f"Lead {message.author.name}: score={score}, tier={tier}")

    # If the lead just became HOT, ping the owner
    if tier == "hot" and not lead.get("notified_owner"):
        await _notify_owner_hot_lead(message.author, lead)
        update_lead(message.author.id, notified_owner=True)

    # Send the response
    # Discord messages have a 2000 char limit
    if len(response) > 2000:
        # Split into chunks
        for i in range(0, len(response), 2000):
            await message.author.send(response[i:i+2000]) if is_dm else await message.channel.send(response[i:i+2000])
    else:
        await message.reply(response) if not is_dm else await message.channel.send(response)


# ====================================================================
# EVENT: Emoji Reaction (🤖 triggers qualification)
# ====================================================================
@bot.event
async def on_raw_reaction_add(payload):
    """When someone reacts with the trigger emoji, start qualifying them."""
    if payload.member is None or payload.member.bot:
        return

    if str(payload.emoji) != Config.TRIGGER_EMOJI:
        return

    channel = bot.get_channel(payload.channel_id)
    if not channel:
        return

    # Start the qualification flow
    lead = get_or_create_lead(payload.member.id, payload.member.name)
    update_lead(payload.member.id, status="qualifying", stage="intro")

    msg = (
        f"Hey {payload.member.mention}! 🤖 You triggered a free consult.\n\n"
        f"Looking to build something? I can help with:\n"
        f"🌐 Web Apps • 🧠 AI Solutions • 📱 Mobile Apps • 🤖 AI Agents\n\n"
        f"**What are you looking to build?**"
    )

    try:
        await payload.member.send(msg)
        add_message_to_lead(payload.member.id, "assistant", msg)
    except discord.Forbidden:
        await channel.send(f"{payload.member.mention} I can't DM you — please enable DMs from server members, then react again! 🤖")


# ====================================================================
# HELPER: Extract qualifying info from conversation
# ====================================================================
async def _extract_qualifying_info(user_id: int, user_message: str, conversation: list):
    """
    Heuristic extraction of qualifying info from the conversation.
    This is a simple keyword-based approach — the AI does the real work,
    but this helps us score leads faster.
    """
    lead = get_lead(user_id)
    if not lead:
        return

    answers = lead.get("qualifying_answers", {})
    msg_lower = user_message.lower()

    # Detect budget mentions
    budget_keywords = {
        "$": "mentioned budget",
        "k ": "k mentioned",
        "thousand": "thousand mentioned",
        "budget": "budget discussed",
    }
    for kw, label in budget_keywords.items():
        if kw in msg_lower and "budget" not in answers:
            answers["budget"] = user_message[:200]
            break

    # Detect timeline mentions
    timeline_keywords = ["asap", "now", "this week", "this month", "next month",
                        "2 weeks", "1 month", "3 months", "quarter", "urgent"]
    for kw in timeline_keywords:
        if kw in msg_lower and "timeline" not in answers:
            answers["timeline"] = user_message[:200]
            break

    # Detect role mentions
    role_keywords = ["founder", "ceo", "cto", "owner", "director", "vp", "manager", "lead"]
    for kw in role_keywords:
        if kw in msg_lower and "role" not in answers:
            answers["role"] = user_message[:200]
            break

    # Detect project mentions — dev services
    project_keywords = ["agent", "chatbot", "bot", "rag", "automation", "ai", "ml", "llm", "gpt",
                       "website", "web app", "saas", "dashboard", "mobile", "app", "ios", "android",
                       "react native", "flutter", "frontend", "backend", "platform"]
    for kw in project_keywords:
        if kw in msg_lower and "project" not in answers:
            answers["project"] = user_message[:200]
            break

    update_lead(user_id, qualifying_answers=answers)


# ====================================================================
# HELPER: Notify owner about hot leads
# ====================================================================
async def _notify_owner_hot_lead(user: discord.Member, lead: dict):
    """Send a DM to the bot owner about a hot lead."""
    if not Config.OWNER_ID:
        log.warning("OWNER_ID not set — cannot notify about hot leads!")
        return

    try:
        owner = await bot.fetch_user(Config.OWNER_ID)
    except discord.NotFound:
        log.error(f"Could not find owner with ID {Config.OWNER_ID}")
        return

    breakdown = get_score_breakdown(lead)
    notification = (
        f"🔥 **HOT LEAD ALERT!** 🔥\n\n"
        f"**User:** {user.name} ({user.id})\n"
        f"**Server:** {user.guild.name if user.guild else 'DM'}\n\n"
        f"{breakdown}\n\n"
        f"**Last message from lead:**\n"
        f"> {lead.get('conversation', [{}])[-1].get('content', 'N/A')[:300]}\n\n"
        f"Take over the conversation! 💪"
    )

    try:
        await owner.send(notification)
        log.info(f"Notified owner about hot lead: {user.name}")
    except discord.Forbidden:
        log.error("Cannot DM owner — they may have DMs closed")


# ====================================================================
# SLASH COMMANDS
# ====================================================================
@bot.tree.command(name="setup", description="(Owner only) Create server channels automatically")
async def setup_command(interaction: discord.Interaction):
    """Creates #welcome, #services, #free-consult, #pricing channels and a role."""
    if interaction.user.id != Config.OWNER_ID:
        await interaction.response.send_message("❌ This command is for the bot owner only.", ephemeral=True)
        return

    await interaction.response.send_message("🔄 Setting up your server channels...", ephemeral=True)

    guild = interaction.guild
    created = []

    # Create channels
    channels_to_create = [
        ("👋 welcome", "Welcome new members here"),
        ("📢 services", "Bot auto-posts services here"),
        ("💬 free-consult", "Get a free AI/web consult"),
        ("💰 pricing", "View pricing tiers"),
        ("📊 showcase", "Show your work/demo here"),
        ("❓ general", "General chat"),
    ]

    for channel_name, topic in channels_to_create:
        # Check if channel already exists
        existing = discord.utils.get(guild.text_channels, name=channel_name.replace(" ", "-"))
        if existing:
            created.append(f"⚠️ #{channel_name} (already exists)")
            continue

        try:
            new_channel = await guild.create_text_channel(
                channel_name,
                topic=topic,
                reason=f"Setup by {interaction.user.name}"
            )
            created.append(f"✅ {new_channel.mention}")
        except discord.Forbidden:
            created.append(f"❌ #{channel_name} (no permission)")
        except Exception as e:
            created.append(f"❌ #{channel_name} ({e})")

    # Post a welcome message in the welcome channel
    welcome_channel = discord.utils.get(guild.text_channels, name="👋-welcome")
    if welcome_channel:
        embed = discord.Embed(
            title="🤖 Dev Assistant Bot — Setup Complete!",
            description=(
                "Hey everyone! 👋 I'm the **dev assistant bot** for a full-stack developer.\n\n"
                "**What I do:**\n"
                "🌐 Web Development (Next.js, React, SaaS)\n"
                "🧠 AI Development (chatbots, RAG, automation)\n"
                "📱 Mobile Apps (React Native, Flutter)\n"
                "🤖 AI Agents (autonomous, multi-agent)\n\n"
                "**How to use me:**\n"
                "💬 DM me to start a private consult\n"
                "🤖 React to any message with 🤖 to trigger a consult\n"
                "📋 Use `/services` to see offerings\n"
                "💰 Use `/pricing` to view pricing\n"
                "📅 Use `/book` to book a call\n\n"
                "**Channels:**\n"
                "• <#welcome> — New member greetings\n"
                "• <#services> — Auto-posted service promos\n"
                "• <#free-consult> — Get qualified by the bot\n"
                "• <#pricing> — Pricing info\n"
                "• <#showcase> — Demos and portfolio"
            ),
            color=discord.Color.purple(),
        )
        await welcome_channel.send(embed=embed)

    # Post services in the services channel
    services_channel = discord.utils.get(guild.text_channels, name="📢-services")
    if services_channel:
        for promo in PROMOTIONAL_MESSAGES[:3]:  # Post first 3 promos
            color_map = {
                "blue": discord.Color.blue(),
                "purple": discord.Color.purple(),
                "green": discord.Color.green(),
                "orange": discord.Color.orange(),
                "gold": discord.Color.gold(),
                "blurple": discord.Color.blurple(),
            }
            color = color_map.get(promo.get("color", "blue"), discord.Color.blue())
            embed = discord.Embed(
                title=promo["title"],
                description=promo["content"],
                color=color,
            )
            embed.set_footer(text="React with 🤖 for a free consult")
            await services_channel.send(embed=embed)

    result = "\n".join(created)
    await interaction.followup.send(f"✅ **Server setup complete!**\n\n{result}", ephemeral=True)


@bot.tree.command(name="post-services", description="(Owner only) Manually post a service promo")
@app_commands.choices(
    service=[
        app_commands.Choice(name="🌐 Web Development", value=0),
        app_commands.Choice(name="🧠 AI Development", value=1),
        app_commands.Choice(name="📱 Mobile Apps", value=2),
        app_commands.Choice(name="🤖 AI Agents", value=3),
        app_commands.Choice(name="💡 Free Consult", value=4),
        app_commands.Choice(name="⚡ Why Work With Me", value=5),
    ]
)
async def post_services_command(
    interaction: discord.Interaction,
    service: app_commands.Choice[int],
):
    """Manually post a promotional message in the current channel."""
    if interaction.user.id != Config.OWNER_ID:
        await interaction.response.send_message("❌ This command is for the bot owner only.", ephemeral=True)
        return

    promo = PROMOTIONAL_MESSAGES[service.value]
    color_map = {
        "blue": discord.Color.blue(),
        "purple": discord.Color.purple(),
        "green": discord.Color.green(),
        "orange": discord.Color.orange(),
        "gold": discord.Color.gold(),
        "blurple": discord.Color.blurple(),
    }
    color = color_map.get(promo.get("color", "blue"), discord.Color.blue())

    embed = discord.Embed(
        title=promo["title"],
        description=promo["content"],
        color=color,
    )
    embed.set_footer(text="React with 🤖 for a free consult • DM for custom quote")
    embed.timestamp = discord.utils.utcnow()

    await interaction.response.send_message("Posted! ✅", ephemeral=True)
    await interaction.channel.send(embed=embed)


@bot.tree.command(name="help", description="See what I can do")
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🤖 AI Sales Concierge — Help",
        description="I'm here to help you explore AI solutions for your business.",
        color=discord.Color.blue(),
    )
    embed.add_field(
        name="💬 Chat with me",
        value="Send me a DM or mention me in any channel to start a conversation.",
        inline=False,
    )
    embed.add_field(
        name="📋 Commands",
        value="`/services` — See my dev services\n"
              "`/pricing` — View pricing tiers\n"
              "`/book` — Book a call with me\n"
              "`/leads` — (Owner only) View lead stats\n"
              "`/setup` — (Owner only) Create server channels\n"
              "`/post-services` — (Owner only) Post a service promo\n"
              "`/reset` — Reset our conversation",
        inline=False,
    )
    embed.add_field(
        name="🎯 Quick Start",
        value=f"React to any message with {Config.TRIGGER_EMOJI} to start a free AI consult!",
        inline=False,
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="services", description="See our AI development services")
async def services_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🛠️ Our AI Development Services",
        description=get_services_summary(),
        color=discord.Color.green(),
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="pricing", description="View pricing tiers")
async def pricing_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="💰 Pricing",
        description=get_pricing_summary(),
        color=discord.Color.gold(),
    )
    case_studies = get_case_studies_summary()
    if case_studies:
        embed.add_field(name="📊 Case Studies", value=case_studies, inline=False)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="book", description="Book a call with our team")
async def book_command(interaction: discord.Interaction):
    if Config.BOOKING_LINK:
        embed = discord.Embed(
            title="📅 Book a Call",
            description=f"Ready to chat? Book a free 15-min consultation:\n\n**[👉 {Config.BOOKING_LINK}]({Config.BOOKING_LINK})**",
            color=discord.Color.purple(),
        )
    else:
        embed = discord.Embed(
            title="📅 Book a Call",
            description="Send me a DM mentioning you'd like to talk to the team, and I'll connect you!",
            color=discord.Color.purple(),
        )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="reset", description="Reset your conversation with the bot")
async def reset_command(interaction: discord.Interaction):
    reset_lead(interaction.user.id)
    await interaction.response.send_message(
        "✅ Our conversation has been reset! Start fresh — what are you working on?",
        ephemeral=True,
    )


@bot.tree.command(name="leads", description="(Owner only) View lead statistics")
async def leads_command(interaction: discord.Interaction):
    if interaction.user.id != Config.OWNER_ID:
        await interaction.response.send_message("❌ This command is for the bot owner only.", ephemeral=True)
        return

    stats = get_lead_stats()
    hot_leads = get_hot_leads()

    embed = discord.Embed(
        title="📊 Lead Statistics",
        color=discord.Color.orange(),
    )
    embed.add_field(name="Total Leads", value=str(stats["total"]), inline=True)
    embed.add_field(name="🔥 Hot", value=str(stats["hot"]), inline=True)
    embed.add_field(name="🌡️ Warm", value=str(stats["warm"]), inline=True)
    embed.add_field(name="❄️ Cold", value=str(stats["cold"]), inline=True)
    embed.add_field(name="🆕 New", value=str(stats["new"]), inline=True)
    embed.add_field(name="✅ Closed", value=str(stats["closed"]), inline=True)

    if hot_leads:
        hot_list = "\n".join([f"• {l['username']} (score: {l['score']})" for l in hot_leads[:5]])
        embed.add_field(name="🔥 Top Hot Leads", value=hot_list, inline=False)

    await interaction.response.send_message(embed=embed, ephemeral=True)


# ====================================================================
# MAIN ENTRY POINT
# ====================================================================
def main():
    # Print config status
    Config.print_status()

    # Check for CRITICAL errors (only DISCORD_TOKEN is critical)
    critical = Config.has_critical_errors()
    if critical:
        print("\n❌ CRITICAL ERROR:")
        print("   The following required values are missing from your .env file:")
        for m in critical:
            print(f"   - {m}")
        print("\n   Bot CANNOT start without DISCORD_TOKEN.")
        print("   Please edit .env and fill in the token, then run again.\n")
        return

    # Show warnings for optional config
    missing = Config.validate()
    optional_missing = [m for m in missing if "AI_KEY" in m or m == "OWNER_ID"]
    if optional_missing:
        print("\n⚠️ OPTIONAL CONFIG MISSING:")
        for m in optional_missing:
            print(f"   - {m}")
        if Config.is_demo_mode():
            print("\n   🎭 DEMO MODE ACTIVE: Bot will use mock responses instead of AI.")
            print("   Add GROQ_API_KEY or OPENAI_API_KEY to .env for full AI-powered responses.\n")
        if not Config.OWNER_ID:
            print("   ⚠️ OWNER_ID not set — bot won't be able to ping you about hot leads.\n")
    else:
        provider = Config.get_ai_provider()
        print(f"\n   🧠 AI ACTIVE: Using {provider.upper()} with model '{Config.OPENAI_MODEL}'\n")

    # Start the bot
    print("\n🚀 Starting bot... Press Ctrl+C to stop.\n")
    try:
        bot.run(Config.DISCORD_TOKEN)
    except discord.LoginFailure:
        print("\n❌ INVALID DISCORD TOKEN — check your .env file!")
        print("   Make sure you copied the FULL token with no extra spaces.")
        print("   If the token was leaked, RESET IT in the Discord Developer Portal.\n")
    except discord.HTTPException as e:
        print(f"\n❌ Discord HTTP error: {e}")
        print("   This might be a rate limit or network issue. Try again in a moment.\n")
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user.")
    except Exception as e:
        print(f"\n❌ Bot crashed: {e}\n")


if __name__ == "__main__":
    main()
