
README — OBX Quiz Bot (Self‑Contained, discord.py)

1) Install Python 3 (macOS)
   - In Terminal: python3 --version
   - If missing, install from https://www.python.org/downloads/

2) Install discord.py
   - Terminal: pip3 install -U discord.py

3) Add your bot token
   - Open obelisk_quiz_bot.py in your editor
   - Replace TOKEN = "YOUR_BOT_TOKEN_HERE" with your real token (quotes kept)

4) Invite the bot to your server
   - Go to https://discord.com/developers/applications → your app → OAuth2 → URL Generator
   - Scopes: bot, applications.commands
   - Bot Permissions: Send Messages, Read Message History, Add Reactions, Manage Messages (optional)
   - Open the generated URL and invite to your server

5) Run the bot
   - In Terminal, cd into the folder where obelisk_quiz_bot.py lives
   - Run: python3 obelisk_quiz_bot.py
   - Terminal will show: "✅ OBX Quiz Bot is online as <name>"

6) Use it in Discord
   - Type !startquiz to begin (anyone can start)
   - The bot shows a 10s countdown, then each question with a live timer
   - Players answer by typing; only messages before time runs out are counted
   - ✅ / ❌ reactions mark correct / incorrect
   - After each question, you’ll see a 3..2..1 next-question countdown
   - Type !endquiz to stop early
