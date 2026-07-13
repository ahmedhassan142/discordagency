# 🤝 Partner Server Strategy Guide

This guide explains how to get your bot into other Discord servers to generate leads.

---

## ⚠️ Important: Discord TOS

**DO NOT do these things — they will get your account banned:**
- ❌ Mass DMing strangers
- ❌ Scraping member lists from other servers
- ❌ Spamming server invite links
- ❌ Using self-bots (automating a user account)

**DO these things instead — they're allowed and effective:**
- ✅ Partner with server admins (get permission first)
- ✅ Provide genuine value in other servers
- ✅ Soft invite (mention your community naturally)
- ✅ Let people come to you voluntarily

---

## 📋 Step 1: Find Partner Servers

Join these AI/dev Discord servers (all free):

### AI & LLM Communities
| Server | Invite Link | Members | Why Join |
|--------|-------------|---------|---------|
| AI Tinkerers | https://discord.gg/aitinkerers | 10,000+ | AI founders & builders |
| LangChain | https://discord.gg/langchain | 50,000+ | AI developers |
| CrewAI | https://discord.gg/crewai | 20,000+ | AI agents community |
| AutoGen | https://discord.gg/autogen | 15,000+ | Microsoft AI agents |
| OpenAI Community | https://discord.gg/openai | 100,000+ | General AI |
| Hugging Face | https://discord.gg/huggingface | 50,000+ | ML community |
| LlamaIndex | https://discord.gg/llamaindex | 15,000+ | RAG community |

### Developer Communities
| Server | Invite Link | Members | Why Join |
|--------|-------------|---------|---------|
| Vercel | https://discord.gg/vercel | 50,000+ | Next.js developers |
| Reactiflux | https://discord.gg/reactiflux | 200,000+ | React developers |
| Python Discord | https://discord.gg/python | 400,000+ | Python developers |
| The Programmer's Hangout | https://discord.gg/programming | 100,000+ | General dev |
| Indie Hackers | https://discord.gg/indiehackers | 50,000+ | Solo founders |

### Startup & SaaS
| Server | Invite Link | Members | Why Join |
|--------|-------------|---------|---------|
| r/SaaS | https://discord.gg/saas | 30,000+ | SaaS founders |
| YC Startup School | https://discord.gg/yc | 20,000+ | Early-stage founders |
| Product Hunt | https://discord.gg/producthunt | 40,000+ | Makers & founders |

---

## 📝 Step 2: DM Template for Server Admins

Copy-paste this template when DMing server admins:

### Template 1 (Short & Direct)
```
Hey [Admin Name]! 👋

I'm a freelance developer and I built a free AI qualifying bot. 
It answers AI/dev questions in the server and helps people figure 
out what they need to build.

Would you be open to adding it to [Server Name]? It's completely 
free, no cost to your members. It just gives helpful answers to 
AI/web dev questions.

Here's the invite link: [YOUR_BOT_INVITE_LINK]

Let me know if you have any questions!
```

### Template 2 (Value-First)
```
Hey [Admin Name]! 👋

Love what you're building with [Server Name]. I'm a developer 
and I noticed your members often ask about AI/web dev projects.

I built a free Discord bot that:
✅ Answers AI/dev questions (powered by GPT-4o/Claude)
✅ Helps members figure out what to build
✅ Recommends tech stacks
✅ 100% free, no ads, no spam

Would you be interested in adding it to your server? 
Here's the link: [YOUR_BOT_INVITE_LINK]

Happy to answer any questions!
```

### Template 3 (Partnership Offer)
```
Hey [Admin Name]! 👋

I run a dev community and I'm looking to partner with other 
AI/dev servers. I have a free AI bot that answers questions 
about web dev, AI, mobile apps, and AI agents.

In exchange for adding my bot to your server, I can:
✅ Mention your server in my community (500+ members)
✅ Share your content on my Twitter (2k+ followers)
✅ Collaborate on future projects

Let me know if you're interested!
```

---

## 🎯 Step 3: Configure Your Bot

After a partner server adds your bot, update your `.env`:

```env
# Your main server invite link
MAIN_SERVER_INVITE=https://discord.gg/yourserver

# Partner server IDs (comma-separated)
# Get server ID: Right-click server name -> Copy ID (Developer Mode)
PARTNER_SERVER_IDS=123456789012345678,987654321098765432
```

### How to Get Your Bot's Invite Link:
1. Go to https://discord.com/developers/applications
2. Click your application
3. OAuth2 → URL Generator
4. Scopes: ✅ bot, ✅ applications.commands
5. Bot Permissions: ✅ Send Messages, ✅ Embed Links, ✅ Read Message History, ✅ Add Reactions
6. Copy the generated URL — share this with partner admins

---

## 🤖 How Your Bot Behaves in Partner Servers

In partner servers, your bot will:

1. **Listen for AI/dev keywords** — "ai", "gpt", "chatbot", "react", "python", etc.
2. **Give helpful answers** — Powered by Groq AI (llama-3.3-70b)
3. **Soft invite** — At the end of each answer, mention your community:
   ```
   "Want more help? Join our dev community: [your invite link]"
   ```
4. **Qualify leads** — If someone DMs the bot, it asks about their project
5. **Save leads** — All conversations saved to leads.json
6. **Alert you** — Hot leads (score 70+) → bot DMs you immediately

**Bot will NOT:**
- ❌ Respond to random chatter (only AI/dev keywords)
- ❌ Spam your invite link
- ❌ DM users without them initiating
- ❌ Read member lists

---

## 📊 Expected Results

| Effort | Servers Partnered | Leads/Month |
|--------|-------------------|-------------|
| 10 DMs to admins | 2-3 servers | 5-15 leads |
| 30 DMs to admins | 5-8 servers | 15-40 leads |
| 50 DMs to admins | 8-15 servers | 40-100 leads |

**Timeline:**
- Week 1: DM 10 admins
- Week 2: 2-3 servers add your bot
- Week 3: First leads come in
- Week 4+: Steady lead flow

---

## 💡 Pro Tips

1. **Personalize each DM** — Don't copy-paste blindly. Mention something specific about their server.
2. **Offer value first** — Don't just ask for a favor. What can you give them?
3. **Follow up** — If no reply in 3 days, send a polite follow-up.
4. **Be patient** — Admins are busy. Don't spam.
5. **Track your outreach** — Use a spreadsheet to track which servers you've contacted.
6. **Start small** — Target 5 servers first, then scale up.

---

## 🚀 Quick Start Checklist

- [ ] Join 5 AI/dev Discord servers from the list above
- [ ] Get your bot's invite link from Developer Portal
- [ ] Set `MAIN_SERVER_INVITE` in `.env` (your main server invite)
- [ ] DM 5 server admins using the template above
- [ ] Wait for replies (3-5 days)
- [ ] When a server adds your bot, add their server ID to `PARTNER_SERVER_IDS`
- [ ] Restart your bot: `python bot.py`
- [ ] Monitor leads in dashboard or `/leads` command

---

Good luck! 🎯
