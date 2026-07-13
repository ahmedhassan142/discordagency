"""
Auto-setup script — connects to Discord, creates channels, posts welcome + services.
Run this ONCE to setup your server. Bot must be OFFLINE when you run this
(otherwise 2 bots will conflict).
"""
import asyncio
import discord
from config import Config
from pitch import PROMOTIONAL_MESSAGES, SERVICES, get_services_summary, get_pricing_summary

intents = discord.Intents.default()
intents.guilds = True
intents.message_content = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"\n{'='*60}")
    print(f"  🔧 Setup Bot Connected as {client.user.name}")
    print(f"{'='*60}\n")

    if not client.guilds:
        print("❌ Bot is not in any server!")
        await client.close()
        return

    guild = client.guilds[0]
    print(f"📍 Server: {guild.name} (id: {guild.id})")
    print(f"👥 Members: {guild.member_count}")
    print()

    # === Step 1: Create channels ===
    print("📝 Step 1: Creating channels...")

    channels_to_create = [
        ("👋-welcome", "Welcome new members here"),
        ("📢-services", "Bot auto-posts services here"),
        ("💬-free-consult", "Get a free AI/web consult"),
        ("💰-pricing", "View pricing tiers"),
        ("📊-showcase", "Show your work/demo here"),
        ("❓-general", "General chat"),
    ]

    created_channels = {}

    for channel_name, topic in channels_to_create:
        existing = discord.utils.get(guild.text_channels, name=channel_name)
        if existing:
            print(f"  ⚠️  #{channel_name} already exists — using it")
            created_channels[channel_name] = existing
        else:
            try:
                new_channel = await guild.create_text_channel(
                    channel_name,
                    topic=topic,
                    reason="Auto-setup by script"
                )
                print(f"  ✅ Created #{channel_name}")
                created_channels[channel_name] = new_channel
            except discord.Forbidden:
                print(f"  ❌ No permission to create #{channel_name}")
            except Exception as e:
                print(f"  ❌ Failed to create #{channel_name}: {e}")

    print()

    # === Step 2: Post welcome message in #welcome ===
    print("👋 Step 2: Posting welcome message...")

    welcome_channel = created_channels.get("👋-welcome")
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
                "• #👋-welcome — New member greetings\n"
                "• #📢-services — Auto-posted service promos\n"
                "• #💬-free-consult — Get qualified by the bot\n"
                "• #💰-pricing — Pricing info\n"
                "• #📊-showcase — Demos and portfolio\n"
                "• #❓-general — General chat"
            ),
            color=discord.Color.purple(),
        )
        embed.set_footer(text="React with 🤖 anywhere to start a free consult!")
        embed.timestamp = discord.utils.utcnow()

        await welcome_channel.send(embed=embed)
        print(f"  ✅ Welcome message posted in #👋-welcome")

    print()

    # === Step 3: Post services in #services ===
    print("📢 Step 3: Posting service promos...")

    services_channel = created_channels.get("📢-services")
    if services_channel:
        color_map = {
            "blue": discord.Color.blue(),
            "purple": discord.Color.purple(),
            "green": discord.Color.green(),
            "orange": discord.Color.orange(),
            "gold": discord.Color.gold(),
            "blurple": discord.Color.blurple(),
        }

        for promo in PROMOTIONAL_MESSAGES:
            color = color_map.get(promo.get("color", "blue"), discord.Color.blue())
            embed = discord.Embed(
                title=promo["title"],
                description=promo["content"],
                color=color,
            )
            embed.set_footer(text="React with 🤖 for a free consult • DM for custom quote")
            embed.timestamp = discord.utils.utcnow()
            await services_channel.send(embed=embed)
            print(f"  ✅ Posted: {promo['title']}")

    print()

    # === Step 4: Post pricing in #pricing ===
    print("💰 Step 4: Posting pricing...")

    pricing_channel = created_channels.get("💰-pricing")
    if pricing_channel:
        embed = discord.Embed(
            title="💰 Pricing Tiers",
            description=get_pricing_summary(),
            color=discord.Color.gold(),
        )
        embed.set_footer(text="DM me for a custom quote • Use /book to schedule a call")
        await pricing_channel.send(embed=embed)
        print(f"  ✅ Pricing posted in #💰-pricing")

    print()

    # === Step 5: Post services overview in #free-consult ===
    print("💬 Step 5: Posting free-consult info...")

    consult_channel = created_channels.get("💬-free-consult")
    if consult_channel:
        embed = discord.Embed(
            title="💬 Free Consultation",
            description=(
                "**Want a free 15-min AI/web/mobile consult?**\n\n"
                "Here's how to get started:\n\n"
                "1️⃣ **DM the bot** — Click my name and send a message\n"
                "2️⃣ **Or react** — React to any message with 🤖\n"
                "3️⃣ **Answer a few questions** — Project, role, timeline, budget\n"
                "4️⃣ **Get matched** — I'll recommend the right service for you\n"
                "5️⃣ **Book a call** — Get a free 15-min consultation\n\n"
                "**What I can help you build:**\n"
                "🌐 Websites & web apps (Next.js, React)\n"
                "🧠 AI chatbots & RAG systems\n"
                "📱 Mobile apps (iOS + Android)\n"
                "🤖 Autonomous AI agents\n\n"
                "💬 **DM me now** to start your free consult!"
            ),
            color=discord.Color.green(),
        )
        embed.set_footer(text="Free • No obligation • 15 minutes")
        await consult_channel.send(embed=embed)
        print(f"  ✅ Free-consult info posted in #💬-free-consult")

    print()

    # === Step 6: Post in #general ===
    print("❓ Step 6: Posting in general...")

    general_channel = created_channels.get("❓-general")
    if general_channel:
        embed = discord.Embed(
            title="👋 Welcome to the community!",
            description=(
                "Hey everyone! 👋\n\n"
                "This is the general chat channel. Feel free to:\n"
                "💬 Ask questions about AI, web dev, mobile apps\n"
                "🤝 Network with other founders & devs\n"
                "📢 Share your projects\n"
                "❓ Get help with your ideas\n\n"
                "**Useful channels:**\n"
                "• <#👋-welcome> — Start here\n"
                "• <#📢-services> — See what I offer\n"
                "• <#💬-free-consult> — Get a free consult\n"
                "• <#💰-pricing> — View pricing\n"
                "• <#📊-showcase> — See demos\n\n"
                "💬 **DM the bot** or **react with 🤖** to start a free consult!"
            ),
            color=discord.Color.blurple(),
        )
        await general_channel.send(embed=embed)
        print(f"  ✅ General message posted in #❓-general")

    print()

    # === Done ===
    print("="*60)
    print("  ✅ SERVER SETUP COMPLETE!")
    print("="*60)
    print()
    print(f"  📍 Server: {guild.name}")
    print(f"  📝 Channels created: {len(created_channels)}")
    print(f"  📢 Messages posted: {3 + len(PROMOTIONAL_MESSAGES)}")
    print()
    print("  📋 Channel IDs (save these for .env):")
    for name, channel in created_channels.items():
        print(f"     {name}: {channel.id}")

    # Save channel IDs to a file for easy access
    with open("channel_ids.txt", "w") as f:
        f.write(f"Server: {guild.name} (id: {guild.id})\n\n")
        f.write("Channel IDs:\n")
        for name, channel in created_channels.items():
            f.write(f"{name} = {channel.id}\n")
        f.write(f"\n\nTo enable auto-promotion, set in .env:\n")
        if "📢-services" in created_channels:
            f.write(f"SERVICES_CHANNEL_ID={created_channels['📢-services'].id}\n")
        if "👋-welcome" in created_channels:
            f.write(f"WELCOME_CHANNEL_ID={created_channels['👋-welcome'].id}\n")

    print()
    print("  💾 Channel IDs saved to: channel_ids.txt")
    print()
    print("  🚀 Now stop this script and run the main bot:")
    print("     python bot.py")
    print()

    await client.close()


def main():
    print("\n" + "="*60)
    print("  🔧 DISCORD SERVER AUTO-SETUP SCRIPT")
    print("="*60)
    print()
    print("This script will:")
    print("  1. Create 6 channels in your server")
    print("  2. Post welcome messages")
    print("  3. Post service promotions")
    print("  4. Post pricing info")
    print("  5. Save channel IDs for later use")
    print()

    if not Config.DISCORD_TOKEN:
        print("❌ DISCORD_TOKEN not set in .env!")
        return

    print("⚠️  Make sure your main bot (bot.py) is STOPPED before running this!")
    print("   (Two bots can't connect with the same token)")
    print()
    print("🚀 Connecting to Discord...")
    print()

    try:
        client.run(Config.DISCORD_TOKEN)
    except discord.LoginFailure:
        print("\n❌ Invalid Discord token!")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
