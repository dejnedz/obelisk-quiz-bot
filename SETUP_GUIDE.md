# 🚀 Obelisk Paradox Quiz Bot - Setup Guide

## Prerequisites
- Python 3.7 or higher installed
- A Discord account
- A Discord server where you have "Manage Server" permissions

## Step 1: Create Your Discord Bot Application

1. **Go to Discord Developer Portal**: [https://discord.com/developers/applications](https://discord.com/developers/applications)
2. **Create New Application**:
   - Click "New Application"
   - Name: "Obelisk Quiz Bot" (or any name you prefer)
   - Click "Create"

3. **Add Bot to Your Application**:
   - In the left sidebar, click "Bot"
   - Click "Add Bot"
   - Give your bot a username (e.g., "OBX Quiz Bot")

4. **Configure Bot Settings**:
   - Scroll down to "Privileged Gateway Intents"
   - ✅ Enable "Message Content Intent" (REQUIRED)
   - ✅ Enable "Server Members Intent"
   - Save changes

5. **Get Your Bot Token**:
   - Click "Reset Token" or copy the existing token
   - ⚠️ **KEEP THIS SECRET!** Never share it or commit it to version control

6. **Invite Bot to Your Server**:
   - Go to "OAuth2" → "URL Generator"
   - Select "bot" under scopes
   - Select these permissions:
     - ✅ Send Messages
     - ✅ Use Slash Commands
     - ✅ Add Reactions
     - ✅ Read Message History
   - Copy the generated URL and open it in your browser
   - Select your server and authorize the bot

## Step 2: Configure Your Bot

1. **Edit `config.py`**:
   - Replace `YOUR_BOT_TOKEN_HERE` with your actual bot token
   - Example: `BOT_TOKEN = "MTIzNDU2Nzg5MDEyMzQ1Njc4OTAxMjM0NTY3ODkwMTIzNDU2Nzg5"`

## Step 3: Run Your Bot

1. **Install Dependencies** (if not already done):
   ```bash
   pip3 install -r requirements.txt
   ```

2. **Run the Bot**:
   ```bash
   python3 obelisk_quiz_bot.py
   ```

3. **Verify Bot is Online**:
   - You should see: "✅ OBX Quiz Bot is online as [BotName]"
   - Check your Discord server - the bot should appear as "Online"

## Step 4: Test Your Bot

1. **In your Discord server, type**: `!startquiz`
2. **The bot should**:
   - Send a countdown message
   - Ask questions one by one
   - React with ✅ for correct answers, ❌ for incorrect
   - Show a leaderboard at the end

3. **To stop a quiz early**: `!endquiz`

## Bot Commands

- `!startquiz` - Start a new quiz
- `!endquiz` - Stop the current quiz

## Troubleshooting

### Bot Not Responding?
- Check if the bot is online in your server
- Verify the bot has the correct permissions
- Check the console for error messages

### "Message Content Intent" Error?
- Go back to Discord Developer Portal
- Enable "Message Content Intent" under Bot → Privileged Gateway Intents

### Bot Can't Join Server?
- Make sure you have "Manage Server" permissions
- Check that the invite URL was generated correctly
- Verify the bot application was created successfully

### Python Errors?
- Make sure you have Python 3.7+ installed
- Run `pip3 install -r requirements.txt` to install dependencies
- Check that `config.py` exists and has your bot token

## Security Notes

- ⚠️ Never share your bot token
- ⚠️ Never commit `config.py` to version control
- ⚠️ If your token is ever exposed, reset it immediately in the Discord Developer Portal

## Need Help?

If you encounter issues:
1. Check the console output for error messages
2. Verify all setup steps were completed
3. Make sure the bot has the required permissions in your server

Happy quizzing! 🎯
