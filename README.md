# 🎯 Obelisk Paradox Quiz Bot

A feature-rich Discord bot for hosting interactive quizzes with dynamic question management, real-time scoring, and comprehensive statistics.

## ✨ Features

### 🎮 Core Quiz Functionality
- **Interactive Quizzes**: Start quizzes with `!startquiz` command
- **Real-time Countdowns**: Visual timers for each question
- **Smart Answer Matching**: Case-insensitive matching with multiple acceptable answers
- **Reaction-based Feedback**: ✅ for correct, ❌ for incorrect answers
- **Automatic Leaderboards**: End-of-quiz rankings with scores
- **Multi-channel Support**: Run quizzes in different channels simultaneously

### 🗄️ Dynamic Question Management
- **Database Storage**: SQLite database for persistent question storage
- **Real-time Updates**: Add, edit, or remove questions without restarting the bot
- **Question Types**: Support for regular and bonus questions with different point values
- **Soft Deletion**: Questions can be deactivated and reactivated later
- **Bulk Operations**: Efficient management of large question sets

### 📊 Advanced Features
- **Quiz Statistics**: Track participation, scores, and performance
- **Session History**: Record all quiz sessions and results
- **User Analytics**: Monitor individual player performance over time
- **Flexible Scoring**: Configurable points per question (1-5 points)
- **Time Management**: Adjustable time limits (5-60 seconds per question)

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- Discord bot token
- Discord server with bot permissions

### Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd obelisk_quiz_bot
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp env.example .env
   # Edit .env with your bot token
   ```

4. **Run the bot**:
   ```bash
   python obelisk_quiz_bot.py
   ```

## 🎯 Commands

### Basic Quiz Commands
- `!startquiz` - Start a new quiz
- `!endquiz` - Stop the current quiz

### Admin Commands (Require Administrator Permission)
- `!addquestion` - Add a new question
- `!listquestions` - List all questions
- `!updatequestion` - Modify existing questions
- `!deletequestion` - Soft delete a question
- `!reactivatequestion` - Reactivate a deleted question
- `!quizstats` - View quiz statistics

## 📝 Question Management

### Adding Questions
```
!addquestion "What is the capital of France? | paris, Paris | 10 | 1 | false"
```

**Format**: `"Question | answer1, answer2, answer3 | time_limit | points | is_bonus"`

**Parameters**:
- `Question`: The quiz question text
- `answers`: Comma-separated list of acceptable answers
- `time_limit`: Seconds allowed to answer (5-60)
- `points`: Points awarded for correct answer (1-5)
- `is_bonus`: Whether it's a bonus question (true/false)

### Updating Questions
```
!updatequestion 1 "question_text:What is 2+2? | points:2"
```

**Available fields**:
- `question_text`: The question text
- `answers`: Comma-separated answer list
- `time_limit`: Time limit in seconds
- `points`: Points awarded
- `is_bonus`: Bonus question flag

### Example Questions

**Regular Question**:
```
!addquestion "What is the in-game currency called? | $obx, obx, OBX | 6 | 1 | false"
```

**Bonus Question**:
```
!addquestion "What kind of artist was recently onboarded? | sprite, sprites, sprite artist | 30 | 2 | true"
```

## 🗄️ Database Structure

The bot uses SQLite with three main tables:

### Questions Table
- `id`: Unique question identifier
- `question_text`: The quiz question
- `answers`: JSON array of acceptable answers
- `time_limit`: Time allowed in seconds
- `points`: Points awarded
- `is_bonus`: Bonus question flag
- `is_active`: Question status
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

### Quiz History Table
- `id`: Session identifier
- `channel_id`: Discord channel ID
- `started_at`: Session start time
- `ended_at`: Session end time
- `total_questions`: Questions in session
- `participants`: Number of participants

### Scores Table
- `id`: Score record identifier
- `quiz_id`: Reference to quiz session
- `user_id`: Discord user ID
- `username`: Display name
- `score`: Total points earned
- `questions_answered`: Questions attempted
- `correct_answers`: Correct responses

## 🚀 Railway Deployment

The bot is ready for Railway deployment with these files:

- `railway.json` - Railway configuration
- `Procfile` - Process definition
- `requirements.txt` - Python dependencies

See [RAILWAY_DEPLOYMENT.md](RAILWAY_DEPLOYMENT.md) for detailed deployment instructions.

## 🔧 Configuration

### Environment Variables
- `DISCORD_BOT_TOKEN`: Your Discord bot token (required)
- `COMMAND_PREFIX`: Bot command prefix (default: `!`)
- `DATABASE_PATH`: SQLite database file path (default: `quiz_questions.db`)

### Bot Permissions
The bot requires these Discord permissions:
- Send Messages
- Read Message History
- Add Reactions
- Use Slash Commands
- Read Message Content

## 🧪 Testing

Run the database test to verify functionality:
```bash
python test_database.py
```

This will test:
- Database initialization
- Question addition/retrieval
- Session management
- Score recording

## 📊 Monitoring

### Bot Status
- Check Railway logs for deployment status
- Monitor bot online status in Discord
- Verify environment variables are set correctly

### Quiz Performance
- Use `!quizstats` to view question counts
- Monitor participation rates
- Track score distributions

## 🔒 Security

### Best Practices
- Never commit bot tokens to version control
- Use environment variables for sensitive data
- Regularly rotate Discord bot tokens
- Monitor bot permissions in Discord
- Use admin commands only in trusted servers

### Permission Management
- Admin commands require "Administrator" permission
- Regular users can only start/stop quizzes
- Question management restricted to administrators

## 🐛 Troubleshooting

### Common Issues

**Bot Not Responding**:
1. Check Railway logs for errors
2. Verify `DISCORD_BOT_TOKEN` is set
3. Ensure bot has proper Discord permissions
4. Check if bot is online in Discord

**Database Errors**:
1. Verify write permissions in Railway
2. Check SQLite support in your plan
3. Look for initialization errors in logs

**Build Failures**:
1. Check `requirements.txt` dependencies
2. Verify Python version compatibility
3. Ensure all required files are present

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

If you need help:
1. Check the troubleshooting section
2. Review Railway logs
3. Verify Discord bot permissions
4. Test locally before deploying

## 🎉 What's New

### Version 2.0 Features
- ✅ Dynamic question management system
- ✅ SQLite database integration
- ✅ Railway deployment support
- ✅ Enhanced admin commands
- ✅ Quiz session tracking
- ✅ Performance analytics
- ✅ Improved error handling
- ✅ Environment variable support

---

**Happy Quizzing! 🎯**

For deployment help, see [RAILWAY_DEPLOYMENT.md](RAILWAY_DEPLOYMENT.md)
