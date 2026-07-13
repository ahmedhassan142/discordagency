"""
Cleanup script — deletes all old messages in channels and reposts new human-like versions.
Run this ONCE to clean up the server. Bot must be OFFLINE when you run this.
"""
import asyncio
import discord
from config import Config
from pitch import PROMOTIONAL_MESSAGES, get_pricing_summary

intents = discord.Intents.default()
intents.guilds = True
intents.message_content = True
intents.messages = True  # Required to read/delete messages

client = discord.Client(intents=intents)

CHANNELS_TO_CLEAN = [
    "👋-welcome",
    "📢-services",
    "💬-free-consult",
    "💰-pricing",
    "📊-showcase",
    "❓-general",
]

@client.event
async def on_ready():
    print(f"\n{'='*60}")
    print(f"  🧹 Cleanup Bot Connected as {client.user.name}")
    print(f"{'='*60}\n")

    if not client.guilds:
        print("❌ Bot is not in any server!")
        await client.close()
        return

    guild = client.guilds[0]
    print(f"📍 Server: {guild.name} (id: {guild.id})\n")

    # === Step 1: Delete all messages in each channel ===
    print("🧹 Step 1: Deleting all old messages...")

    for channel_name in CHANNELS_TO_CLEAN:
        channel = discord.utils.get(guild.text_channels, name=channel_name)
        if not channel:
            print(f"  ⚠️  #{channel_name} not found")
            continue

        deleted_count = 0
        try:
            # Delete messages in batches (Discord allows bulk delete up to 100)
            # Note: Can only bulk delete messages < 14 days old
            # For older messages, delete one by one
            async for message in channel.history(limit=None):
                try:
                    await message.delete()
                    deleted_count += 1
                    await asyncio.sleep(0.5)  # Rate limit safety
                except discord.Forbidden:
                    print(f"  ❌ No permission to delete in #{channel_name}")
                    break
                except discord.HTTPException as e:
                    if "rate limit" in str(e).lower():
                        await asyncio.sleep(2)
                        continue
                    print(f"  ⚠️  Error deleting message: {e}")

            print(f"  ✅ Deleted {deleted_count} messages from #{channel_name}")
        except Exception as e:
            print(f"  ❌ Error in #{channel_name}: {e}")

    print()

    # === Step 2: Repost human-like content ===
    print("📝 Step 2: Posting new human-like content...")

    # === #welcome ===
    welcome_channel = discord.utils.get(guild.text_channels, name="👋-welcome")
    if welcome_channel:
        embed = discord.Embed(
            title="👋 Welcome to the Community!",
            description=(
                "Hey everyone! 👋\n\n"
                "Welcome to our community! This is a place where you can:\n\n"
                "💬 Get help with your projects\n"
                "🤝 Network with other founders & developers\n"
                "📢 Share your work and ideas\n"
                "❓ Ask questions about AI, web dev, mobile apps\n\n"
                "**Looking to build something?**\n"
                "I'm a full-stack developer specializing in:\n"
                "🌐 Web Development (Next.js, React, SaaS)\n"
                "🧠 AI Development (chatbots, RAG, automation)\n"
                "📱 Mobile Apps (React Native, Flutter)\n"
                "🤖 AI Agents (autonomous, multi-agent)\n\n"
                "**Want a free consult?**\n"
                "💬 DM me directly\n"
                "🤖 React to any message with 🤖 emoji\n"
                "📋 Use `/services` to see offerings\n"
                "💰 Use `/pricing` to view pricing\n\n"
                "Looking forward to connecting! 🚀"
            ),
            color=discord.Color.purple(),
        )
        await welcome_channel.send(embed=embed)
        print(f"  ✅ Posted welcome message in #👋-welcome")

    # === #services ===
    services_channel = discord.utils.get(guild.text_channels, name="📢-services")
    if services_channel:
        color_map = {
            "blue": discord.Color.blue(),
            "purple": discord.Color.purple(),
            "green": discord.Color.green(),
            "orange": discord.Color.orange(),
            "gold": discord.Color.gold(),
            "blurple": discord.Color.blurple(),
        }

        # Intro message
        intro_embed = discord.Embed(
            title="🛠️ My Development Services",
            description=(
                "Hey! Here's what I can build for you:\n\n"
                "🌐 **Web Development** — $2k-$25k\n"
                "🧠 **AI Development** — $5k-$50k\n"
                "📱 **Mobile Apps** — $8k-$50k\n"
                "🤖 **AI Agents** — $5k-$50k\n\n"
                "Details below 👇"
            ),
            color=discord.Color.purple(),
        )
        await services_channel.send(embed=intro_embed)

        # Post all service promos
        for promo in PROMOTIONAL_MESSAGES:
            color = color_map.get(promo.get("color", "blue"), discord.Color.blue())
            embed = discord.Embed(
                title=promo["title"],
                description=promo["content"],
                color=color,
            )
            embed.set_footer(text="DM me or react with 🤖 for a free consult")
            await services_channel.send(embed=embed)
            print(f"  ✅ Posted: {promo['title']}")

    # === #pricing ===
    pricing_channel = discord.utils.get(guild.text_channels, name="💰-pricing")
    if pricing_channel:
        embed = discord.Embed(
            title="💰 Pricing Tiers",
            description=get_pricing_summary(),
            color=discord.Color.gold(),
        )
        embed.set_footer(text="DM me for a custom quote • Use /book to schedule a call")
        await pricing_channel.send(embed=embed)
        print(f"  ✅ Posted pricing in #💰-pricing")

    # === #free-consult ===
    consult_channel = discord.utils.get(guild.text_channels, name="💬-free-consult")
    if consult_channel:
        embed = discord.Embed(
            title="💬 Free Consultation",
            description=(
                "**Want a free 15-min consult?**\n\n"
                "Here's how to get started:\n\n"
                "1️⃣ **DM me** — Click my name and send a message\n"
                "2️⃣ **Or react** — React to any message with 🤖\n"
                "3️⃣ **Answer a few questions** — Project, role, timeline, budget\n"
                "4️⃣ **Get matched** — I'll recommend the right solution for you\n"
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
        print(f"  ✅ Posted free-consult info in #💬-free-consult")

    # === #showcase ===
    showcase_channel = discord.utils.get(guild.text_channels, name="📊-showcase")
    if showcase_channel:
        embed = discord.Embed(
            title="📊 Showcase",
            description=(
                "This channel is for demos, portfolio, and project showcases!\n\n"
                "**Coming soon:**\n"
                "🚀 Live AI agent demos\n"
                "📱 Mobile app previews\n"
                "🌐 Web app showcases\n"
                "📊 Case studies\n\n"
                "Stay tuned! In the meantime, DM me if you want to see specific demos."
            ),
            color=discord.Color.blurple(),
        )
        await showcase_channel.send(embed=embed)
        print(f"  ✅ Posted showcase info in #📊-showcase")

    # === #general ===
    general_channel = discord.utils.get(guild.text_channels, name="❓-general")
    if general_channel:
        embed = discord.Embed(
            title="👋 Hey everyone!",
            description=(
                "Welcome to the general chat! 👋\n\n"
                "Feel free to:\n"
                "💬 Ask questions about AI, web dev, mobile apps\n"
                "🤝 Network with other founders & devs\n"
                "📢 Share your projects\n"
                "❓ Get help with your ideas\n\n"
                "**Useful channels:**\n"
                "• #👋-welcome — Start here\n"
                "• #📢-services — See what I offer\n"
                "• #💬-free-consult — Get a free consult\n"
                "• #💰-pricing — View pricing\n"
                "• #📊-showcase — See demos\n\n"
                "💬 **DM me** or **react with 🤖** to start a free consult!"
            ),
            color=discord.Color.blurple(),
        )
        await general_channel.send(embed=embed)
        print(f"  ✅ Posted general message in #❓-general")

    print()
    print("="*60)
    print("  ✅ SERVER CLEANUP COMPLETE!")
    print("="*60)
    print()
    print("  🧹 All old messages deleted")
    print("  📝 New human-like messages posted")
    print("  🚀 Now run the main bot: python bot.py")
    print()

    await client.close()


def main():
    print("\n" + "="*60)
    print("  🧹 DISCORD SERVER CLEANUP SCRIPT")
    print("="*60)
    print()
    print("This script will:")
    print("  1. DELETE all messages in all 6 channels")
    print("  2. POST new human-like content")
    print("  3. Make it look like a developer posting, not a bot")
    print()
    print("⚠️  Make sure your main bot is STOPPED before running this!")
    print()

    if not Config.DISCORD_TOKEN:
        print("❌ DISCORD_TOKEN not set in .env!")
        return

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
