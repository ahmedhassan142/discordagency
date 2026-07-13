# 🤖 Discord Dev Lead Generation Bot

A Python Discord bot that automates **lead generation → qualification → pitching → hot-lead alerts** for freelance developers offering Web Dev + AI Dev + Mobile App Dev + AI Agents Dev services.

## 🎯 What This Bot Does

1. **Welcomes new members** — auto-DMs anyone who joins your server
2. **AI qualifying conversation** — powered by Groq (llama-3.3-70b) or OpenAI GPT-4o
3. **Lead scoring** — scores each lead 0-100 and tiers them (hot/warm/cold)
4. **Auto-pitch** — delivers your services, pricing, and case studies
5. **Hot lead alerts** — DMs YOU the moment a hot lead is ready
6. **Lead database** — saves every conversation to `leads.json`
7. **Slash commands** — `/help`, `/services`, `/pricing`, `/book`, `/leads`, `/setup`, `/post-services`, `/reset`
8. **Emoji trigger** — react with 🤖 to start a consult
9. **Auto-promotion** — posts service promos every 6 hours automatically

## 🛠️ Services This Bot Sells

| Service | Price Range | Timeline |
|---------|-------------|----------|
| 🌐 Web Development | $2,000 - $25,000 | 2-8 weeks |
| 🧠 AI Development | $5,000 - $50,000 | 3-10 weeks |
| 📱 Mobile App Development | $8,000 - $50,000 | 4-12 weeks |
| 🤖 AI Agents Development | $5,000 - $50,000 | 3-8 weeks |

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure `.env`

Copy `.env.example` to `.env` and fill in:

```env
DISCORD_TOKEN=your_discord_bot_token
OWNER_ID=your_discord_user_id
GROQ_API_KEY=your_groq_api_key
SERVICES_CHANNEL_ID=your_services_channel_id
WELCOME_CHANNEL_ID=your_welcome_channel_id
```

### 3. Get Your Tokens

| Token | Where to Get |
|-------|--------------|
| Discord Bot Token | https://discord.com/developers/applications → Bot → Reset Token |
| Your Discord User ID | Discord Settings → Advanced → Developer Mode ON → Right-click your name → Copy ID |
| Groq API Key | https://console.groq.com/keys |
| OpenAI API Key (optional) | https://platform.openai.com/api-keys |

### 4. Enable Privileged Intents

In Discord Developer Portal → Bot → Privileged Gateway Intents:
- ✅ Presence Intent
- ✅ Server Members Intent
- ✅ Message Content Intent

### 5. Invite Bot to Your Server

Use OAuth2 URL Generator with scopes: `bot`, `applications.commands`

### 6. Setup Your Server

```bash
python setup_server.py
```

This creates 6 channels: #welcome, #services, #free-consult, #pricing, #showcase, #general

### 7. Run the Bot

```bash
python bot.py
```

## 📁 Project Structure

```
discord-sales-bot/
├── bot.py              # Main bot entry point
├── config.py           # Loads settings from .env
├── conversation.py     # AI conversation handler (Groq/OpenAI)
├── qualifier.py        # Lead scoring logic (0-100)
├── pitch.py            # Services, pricing, promotional messages
├── leads.py            # JSON-based lead database
├── setup_server.py     # One-time server setup script
├── cleanup_server.py   # Delete old messages + repost
├── demo_simulation.py  # Test script (no Discord needed)
├── .env.example        # Template config file
├── .gitignore
├── requirements.txt
└── README.md
```

## 🎨 Customizing

### Edit Your Services
Open `pitch.py` and edit the `SERVICES` dict, `PRICING_TIERS` list, and `PROMOTIONAL_MESSAGES`.

### Edit Bot Personality
Open `conversation.py` and edit the `build_system_prompt()` function.

### Change Auto-Promotion Interval
In `.env`:
```env
AUTOPOST_INTERVAL_HOURS=6
```

## 🔥 Lead Scoring

| Criteria | Max Points |
|----------|-----------|
| Budget mentioned | 30 |
| Project fit (web/AI/mobile/agents) | 25 |
| Timeline urgency | 20 |
| Authority (founder/CTO/manager) | 15 |
| Conversation engagement | 10 |

**Lead tiers:**
- 🔥 **HOT** (70-100) → Bot DMs you immediately
- 🌡️ **WARM** (40-69) → Bot pitches softly
- ❄️ **COLD** (1-39) → Bot shares resources

## 🛡️ Security

- `.env` file is gitignored — secrets never committed
- All tokens loaded from environment variables
- `.env.example` template provided for setup

## 📝 License

MIT License — feel free to use this for your own dev business!
