# 🚀 Railway Deployment Guide for Obelisk Paradox Quiz Bot

This guide will help you deploy your Discord quiz bot to Railway, a modern hosting platform that makes deployment simple and reliable.

## Prerequisites

1. **GitHub Account** - Your code needs to be in a GitHub repository
2. **Railway Account** - Sign up at [railway.app](https://railway.app)
3. **Discord Bot Token** - From the Discord Developer Portal

## Step 1: Prepare Your Repository

1. **Push your code to GitHub** (if not already done):
   ```bash
   git add .
   git commit -m "Add Railway deployment support and dynamic quiz management"
   git push origin main
   ```

2. **Ensure these files are in your repository**:
   - `obelisk_quiz_bot.py` - Main bot file
   - `quiz_database.py` - Database management
   - `requirements.txt` - Python dependencies
   - `railway.json` - Railway configuration
   - `Procfile` - Process definition

## Step 2: Deploy to Railway

1. **Go to Railway Dashboard**:
   - Visit [railway.app](https://railway.app)
   - Sign in with your GitHub account

2. **Create New Project**:
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Click "Deploy Now"

3. **Configure Environment Variables**:
   - In your project dashboard, go to "Variables" tab
   - Add these environment variables:

   ```
   DISCORD_BOT_TOKEN=your_actual_bot_token_here
   COMMAND_PREFIX=!
   ```

4. **Wait for Deployment**:
   - Railway will automatically build and deploy your bot
   - You can monitor the build logs in real-time
   - The bot will start automatically once deployment is complete

## Step 3: Verify Deployment

1. **Check Bot Status**:
   - In Railway dashboard, check if the service is running
   - Look for any error messages in the logs

2. **Test Bot Commands**:
   - Go to your Discord server
   - Try the basic commands:
     - `!startquiz` - Start a quiz
     - `!endquiz` - Stop a quiz

3. **Test Admin Commands** (if you have admin permissions):
   - `!quizstats` - View quiz statistics
   - `!listquestions` - List all questions

## Step 4: Update Quiz Questions

Now you can dynamically manage your quiz questions using these admin commands:

### Add New Questions
```
!addquestion "What is the capital of France? | paris, Paris | 10 | 1 | false"
```

**Format**: `"Question | answer1, answer2, answer3 | time_limit | points | is_bonus"`

### List All Questions
```
!listquestions
```
Shows all questions with their IDs, status, and basic info.

### Update Existing Questions
```
!updatequestion 1 "question_text:What is 2+2? | points:2"
```

**Available fields**: `question_text`, `answers`, `time_limit`, `points`, `is_bonus`

### Delete Questions (Soft Delete)
```
!deletequestion 1
```
Sets the question to inactive (can be reactivated later).

### Reactivate Deleted Questions
```
!reactivatequestion 1
```
Brings back a deleted question.

### View Statistics
```
!quizstats
```
Shows counts of active/inactive questions and types.

## Environment Variables Reference

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `DISCORD_BOT_TOKEN` | Your Discord bot token | ✅ Yes | None |
| `COMMAND_PREFIX` | Bot command prefix | ❌ No | `!` |
| `DATABASE_PATH` | SQLite database file path | ❌ No | `quiz_questions.db` |

## Troubleshooting

### Bot Not Responding
1. Check Railway logs for errors
2. Verify `DISCORD_BOT_TOKEN` is set correctly
3. Ensure bot has proper Discord permissions
4. Check if bot is online in your Discord server

### Database Errors
1. Verify the bot has write permissions in Railway
2. Check if SQLite is supported in your Railway plan
3. Look for database initialization errors in logs

### Build Failures
1. Check `requirements.txt` for correct dependencies
2. Ensure Python version compatibility
3. Verify all required files are in the repository

### Permission Issues
- Admin commands require "Administrator" permission in Discord
- Make sure your user has the right permissions in the server

## Railway-Specific Features

### Automatic Restarts
- Railway automatically restarts your bot if it crashes
- Configured in `railway.json` with restart policies

### Environment Management
- Use Railway's environment variable system for secure token storage
- Never commit your `.env` file to version control

### Scaling
- Railway can automatically scale your bot based on usage
- Monitor resource usage in the dashboard

### Logs
- Access real-time logs in Railway dashboard
- Useful for debugging and monitoring bot performance

## Security Best Practices

1. **Never commit tokens** to version control
2. **Use environment variables** for sensitive data
3. **Regularly rotate** your Discord bot token
4. **Monitor bot permissions** in Discord
5. **Use admin commands** only in trusted servers

## Support

If you encounter issues:

1. **Check Railway logs** first
2. **Verify environment variables** are set correctly
3. **Test locally** before deploying
4. **Check Discord bot permissions**
5. **Review Railway documentation** at [docs.railway.app](https://docs.railway.app)

## Next Steps

Once deployed, you can:

1. **Customize questions** for your specific needs
2. **Add more bonus questions** to increase engagement
3. **Monitor quiz statistics** to see how players perform
4. **Scale your bot** as your community grows

Happy quizzing! 🎯
