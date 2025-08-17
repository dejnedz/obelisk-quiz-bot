
# Obelisk Paradox Quiz Bot (discord.py)
# Features:
# - Anyone can start/stop with !startquiz / !endquiz
# - 10s pre-quiz countdown (single edited message)
# - Randomized question order; bonus question always last (30s, 2 points)
# - Per-question visible countdown (single edited message)
# - "Next question in 3..2..1" countdown between questions (same message)
# - ✅ / ❌ reactions for correct/incorrect (not announced in text)
# - Strict cutoff: only messages sent before timer ends are counted
# - One attempt per user per question (but multi-match scoring inside a single message where specified)
# - Case-insensitive matching; accepts specified variants
# - Leaderboard at the end
# - Dynamic quiz management with database storage

import discord
from discord.ext import commands
import asyncio
import random
import re
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ==================== CONFIG ====================
# Try to get token from environment variable first, then config.py
TOKEN = os.getenv('DISCORD_BOT_TOKEN')
if not TOKEN:
    try:
        from config import BOT_TOKEN
        TOKEN = BOT_TOKEN
    except ImportError:
        print("⚠️  No bot token found! Please set DISCORD_BOT_TOKEN environment variable or create config.py")
        print("See the README for setup instructions.")
        exit(1)

# Check if token is still placeholder
if TOKEN == "YOUR_BOT_TOKEN_HERE":
    print("❌ Please set your actual Discord bot token in environment variables or config.py")
    print("Go to Railway Variables tab and add: DISCORD_BOT_TOKEN=your_actual_token")
    exit(1)

COMMAND_PREFIX = os.getenv('COMMAND_PREFIX', '!')

# Initialize database with error handling
try:
    from quiz_database import QuizDatabase
    db = QuizDatabase()
    print("✅ Database initialized successfully")
except Exception as e:
    print(f"❌ Database initialization failed: {e}")
    print("Bot will continue without database functionality")
    db = None

# ==================== BOT SETUP ====================
intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
intents.guilds = True
intents.reactions = True
intents.members = True

bot = commands.Bot(command_prefix=COMMAND_PREFIX, intents=intents)

# State per channel (so you can run in one channel at a time safely)
class QuizState:
    def __init__(self, channel: discord.TextChannel):
        self.channel = channel
        self.active = False
        self.current_q_index = 0
        self.question_order = []
        self.countdown_message: discord.Message | None = None
        self.timer_task: asyncio.Task | None = None
        self.deadline = 0.0
        self.accepting_answers = False
        self.answered_users_for_q = set()  # users who already attempted for this question
        self.scores = {}  # {member: points}
        self.current_question_tuple = None  # (q, answers, secs, points)
        self.session_id = None  # Database session ID
        self.participants = set()  # Track unique participants

# channel_id -> QuizState
quizzes: dict[int, QuizState] = {}

def normalize(s: str) -> str:
    # Remove all spaces and hyphens, convert to lowercase
    normalized = re.sub(r'[\s\-]+', '', s.strip().lower())
    return normalized

def count_multi_matches(content_norm: str, answers: list[str]) -> int:
    # count how many distinct correct phrases are present in the single message content
    found = 0
    used = set()
    for ans in answers:
        a = normalize(ans)
        if a in used:
            continue
        if a in content_norm:
            found += 1
            used.add(a)
    return found

async def pre_quiz_countdown(state: QuizState):
    # Create or edit a single message for the 3-second countdown
    msg = await state.channel.send("🎯 **The Obelisk Paradox Quiz is about to begin!**")
    state.countdown_message = msg
    await asyncio.sleep(1)
    for i in range(3, 0, -1):
        try:
            await msg.edit(content=f"🎯 **The Obelisk Paradox Quiz is about to begin!**\nGame starts in **{i}** ⏳")
        except discord.HTTPException:
            pass
        await asyncio.sleep(1)
    # Small pause before first question appears
    try:
        await msg.edit(content="🎯 **Go!**")
    except discord.HTTPException:
        pass
    await asyncio.sleep(0.5)

async def ask_one_question(state: QuizState, qnum: int, question: str, answers: list[str], seconds: int, points: int):
    # Reset per-question state
    state.answered_users_for_q = set()
    state.accepting_answers = True

    # If this isn't the first question, show countdown first
    if qnum > 1:
        countdown_msg = await state.channel.send("⏭️ **Next question in:** **3**")
        for i in range(3, 0, -1):
            try:
                await countdown_msg.edit(content=f"⏭️ **Next question in:** **{i}**")
            except discord.HTTPException:
                pass
            await asyncio.sleep(1)
        # Edit the countdown message to show the question
        text_header = f"**Q{qnum}: {question}** ⏳ ({seconds}s)"
        question_msg = await countdown_msg.edit(content=text_header)
    else:
        # First question - just send the question
        text_header = f"**Q{qnum}: {question}** ⏳ ({seconds}s)"
        question_msg = await state.channel.send(text_header)
    
    state.countdown_message = question_msg

    loop = asyncio.get_event_loop()
    start = loop.time()
    deadline = start + seconds
    state.deadline = deadline

    # Countdown loop with live edits - update timer emoji
    while True:
        now = loop.time()
        remaining = int(round(deadline - now))
        if remaining <= 0:
            break
        try:
            await question_msg.edit(content=f"**Q{qnum}: {question}** ⏳ ({remaining}s)")
        except discord.HTTPException:
            pass
        await asyncio.sleep(1)

    # Time is up - keep question visible but mark as finished
    state.accepting_answers = False
    
    # Process all pending reactions now that timer is over
    if hasattr(state, 'pending_reactions'):
        for reaction_data in state.pending_reactions:
            message = reaction_data['message']
            awarded = reaction_data['awarded']
            user = reaction_data['user']
            
            # Add reaction and record score
            if awarded > 0:
                try:
                    await message.add_reaction("✅")
                except discord.HTTPException:
                    pass
                state.scores[user] = state.scores.get(user, 0) + awarded
            else:
                try:
                    await message.add_reaction("❌")
                except discord.HTTPException:
                    pass
        
        # Clear pending reactions for next question
        state.pending_reactions = []
    
    # Keep the question visible but hide content with single blindfold emoji
    try:
        # Replace question content with single blindfold emoji to hide it
        await question_msg.edit(content=f"**Q{qnum}: 🤐** ✅ **Finished**")
    except discord.HTTPException:
        pass
    # brief pause before next question countdown
    await asyncio.sleep(0.8)

async def run_quiz(state: QuizState):
    try:
        state.active = True
        state.scores = {}
        state.participants = set()
        
        # Start database session if available
        if db:
            try:
                state.session_id = db.start_quiz_session(state.channel.id)
            except Exception as e:
                print(f"Warning: Could not start database session: {e}")
                state.session_id = None
        
        # Get questions from database or use fallback
        if db:
            try:
                regular_questions = db.get_regular_questions()
                bonus_questions = db.get_bonus_questions()
            except Exception as e:
                print(f"Warning: Could not get questions from database: {e}")
                regular_questions = []
                bonus_questions = []
        else:
            regular_questions = []
            bonus_questions = []
        
        # Fallback questions if database fails
        if not regular_questions:
            fallback_questions = [
                ("On which blockchain is Obelisk Paradox built?", ["solana"], 8, 1),
                ("What is the in-game currency called?", ["$obx", "obx"], 6, 1),
                ("What does PvP stand for?", ["player vs player", "player v player", "player versus player"], 10, 1),
            ]
            regular_questions = fallback_questions
            bonus_questions = [("What kind of artist was recently onboarded? (Bonus: 2 points!)", ["sprite", "sprites"], 30, 2)]
        
        # Randomize regular questions and add bonus questions at the end
        state.question_order = regular_questions[:]
        random.shuffle(state.question_order)
        
        # Add bonus questions at the end
        for bonus_q in bonus_questions:
            state.question_order.append(bonus_q)

        # pre-quiz countdown
        await pre_quiz_countdown(state)

        # ask each question
        for idx, (q, a, secs, pts) in enumerate(state.question_order, start=1):
            state.current_q_index = idx
            state.current_question_tuple = (q, a, secs, pts)

            await ask_one_question(state, idx, q, a, secs, pts)

            if not state.active:
                break

        # Quiz finished
        state.active = False
        
        # Record final scores in database if available
        if db and state.session_id:
            try:
                total_participants = len(state.participants)
                total_questions = len(state.question_order)
                db.end_quiz_session(state.session_id, total_questions, total_participants)
                
                # Record individual scores
                for user, score in state.scores.items():
                    # Count questions answered and correct answers for this user
                    questions_answered = sum(1 for u in state.answered_users_for_q if u == user)
                    correct_answers = score  # Assuming 1 point per correct answer
                    db.record_score(state.session_id, user.id, user.display_name, score, questions_answered, correct_answers)
            except Exception as e:
                print(f"Warning: Could not record scores to database: {e}")
        
        # Show leaderboard
        if len(state.scores) == 0:
            await state.channel.send("🏁 **Quiz finished!** No scores recorded this time.")
        else:
            # sort by score desc
            lb = sorted(state.scores.items(), key=lambda kv: kv[1], reverse=True)
            lines = [f"**{member.display_name}** — {pts} pts" for member, pts in lb]
            await state.channel.send("🏁 **Quiz finished!**\n\n🏆 **Final Leaderboard** 🏆\n" + "\n".join(lines))
    
    except Exception as e:
        print(f"Error in run_quiz: {e}")
        await state.channel.send("❌ **An error occurred during the quiz. Please try again.**")
        state.active = False

@bot.command(name="startquiz")
async def startquiz(ctx: commands.Context):
    try:
        ch = ctx.channel
        state = quizzes.get(ch.id)
        if state and state.active:
            await ctx.send("⚠️ A quiz is already running in this channel.")
            return

        # (Re)create state for this channel
        state = QuizState(channel=ch)
        quizzes[ch.id] = state

        await run_quiz(state)
    except Exception as e:
        print(f"Error in startquiz command: {e}")
        await ctx.send("❌ **An error occurred while starting the quiz. Please try again.**")

@bot.command(name="endquiz")
async def endquiz(ctx: commands.Context):
    try:
        ch = ctx.channel
        state = quizzes.get(ch.id)
        if not state or not state.active:
            await ctx.send("ℹ️ No active quiz to stop in this channel.")
            return
        state.active = False
        state.accepting_answers = False
        await ctx.send("🛑 **Quiz stopped.**")
    except Exception as e:
        print(f"Error in endquiz command: {e}")
        await ctx.send("❌ **An error occurred while stopping the quiz.**")

# ==================== QUIZ MANAGEMENT COMMANDS ====================

@bot.command(name="addquestion")
@commands.has_permissions(administrator=True)
async def add_question(ctx: commands.Context, *, question_data: str):
    """Add a new question to the quiz database. Format: "Question text | answer1, answer2, answer3 | time_limit | points | is_bonus"
    Example: !addquestion "What is 2+2? | 4, four, four | 10 | 1 | false"
    """
    if not db:
        await ctx.send("❌ **Database not available.** Cannot add questions.")
        return
    
    try:
        # Parse the question data
        parts = question_data.split(" | ")
        if len(parts) != 5:
            await ctx.send("❌ **Invalid format!** Use: `!addquestion \"Question | answer1, answer2 | time | points | bonus\"`")
            return
        
        question_text = parts[0].strip()
        answers = [ans.strip() for ans in parts[1].split(",")]
        time_limit = int(parts[2].strip())
        points = int(parts[3].strip())
        is_bonus = parts[4].strip().lower() == "true"
        
        # Validate inputs
        if time_limit < 5 or time_limit > 60:
            await ctx.send("❌ **Invalid time limit!** Must be between 5-60 seconds.")
            return
        
        if points < 1 or points > 5:
            await ctx.send("❌ **Invalid points!** Must be between 1-5 points.")
            return
        
        # Add to database
        success = db.add_question(question_text, answers, time_limit, points, is_bonus)
        
        if success:
            bonus_text = "⭐ Bonus" if is_bonus else "📝 Regular"
            await ctx.send(f"✅ **Question added successfully!**\n\n**{bonus_text} Question:** {question_text}\n**Answers:** {', '.join(answers)}\n**Time:** {time_limit}s\n**Points:** {points}")
        else:
            await ctx.send("❌ **Failed to add question.** Please try again.")
            
    except ValueError:
        await ctx.send("❌ **Invalid number format!** Time limit and points must be numbers.")
    except Exception as e:
        await ctx.send(f"❌ **Error:** {str(e)}")

@bot.command(name="listquestions")
@commands.has_permissions(administrator=True)
async def list_questions(ctx: commands.Context):
    """List all questions in the database with their IDs"""
    if not db:
        await ctx.send("❌ **Database not available.** Cannot list questions.")
        return
    
    try:
        questions = db.list_all_questions()
        
        if not questions:
            await ctx.send("📝 **No questions found in database.**")
            return
        
        # Create paginated response (Discord has 2000 character limit)
        response = "📝 **Quiz Questions Database**\n\n"
        
        for q_id, question_text, answers, time_limit, points, bonus, status in questions:
            # Truncate long questions
            display_question = question_text[:100] + "..." if len(question_text) > 100 else question_text
            display_answers = ', '.join(answers[:3]) + "..." if len(answers) > 3 else ', '.join(answers)
            
            line = f"**ID {q_id}** {bonus} {status}\n{display_question}\n**Answers:** {display_answers}\n**Time:** {time_limit}s | **Points:** {points}\n\n"
            
            if len(response + line) > 1900:
                await ctx.send(response)
                response = ""
            
            response += line
        
        if response:
            await ctx.send(response)
    
    except Exception as e:
        await ctx.send(f"❌ **Error listing questions:** {str(e)}")

@bot.command(name="updatequestion")
@commands.has_permissions(administrator=True)
async def update_question(ctx: commands.Context, question_id: int, *, update_data: str):
    """Update an existing question. Format: "field:value | field:value"
    Example: !updatequestion 1 "question_text:What is 3+3? | points:2"
    Available fields: question_text, answers, time_limit, points, is_bonus
    """
    if not db:
        await ctx.send("❌ **Database not available.** Cannot update questions.")
        return
    
    try:
        # Check if question exists
        question = db.get_question_by_id(question_id)
        if not question:
            await ctx.send(f"❌ **Question ID {question_id} not found!**")
            return
        
        # Parse update data
        updates = {}
        parts = update_data.split(" | ")
        
        for part in parts:
            if ":" in part:
                field, value = part.split(":", 1)
                field = field.strip()
                value = value.strip()
                
                if field == "answers":
                    updates[field] = [ans.strip() for ans in value.split(",")]
                elif field in ["time_limit", "points"]:
                    updates[field] = int(value)
                elif field == "is_bonus":
                    updates[field] = value.lower() == "true"
                elif field == "question_text":
                    updates[field] = value
                else:
                    await ctx.send(f"❌ **Invalid field:** {field}")
                    return
        
        # Validate inputs
        if "time_limit" in updates and (updates["time_limit"] < 5 or updates["time_limit"] > 60):
            await ctx.send("❌ **Invalid time limit!** Must be between 5-60 seconds.")
            return
        
        if "points" in updates and (updates["points"] < 1 or updates["points"] > 5):
            await ctx.send("❌ **Invalid points!** Must be between 1-5 points.")
            return
        
        # Update in database
        success = db.update_question(question_id, **updates)
        
        if success:
            await ctx.send(f"✅ **Question {question_id} updated successfully!**")
        else:
            await ctx.send("❌ **Failed to update question.** Please try again.")
            
    except ValueError:
        await ctx.send("❌ **Invalid number format!** Time limit and points must be numbers.")
    except Exception as e:
        await ctx.send(f"❌ **Error:** {str(e)}")

@bot.command(name="deletequestion")
@commands.has_permissions(administrator=True)
async def delete_question(ctx: commands.Context, question_id: int):
    """Soft delete a question (sets it to inactive)"""
    if not db:
        await ctx.send("❌ **Database not available.** Cannot delete questions.")
        return
    
    try:
        # Check if question exists
        question = db.get_question_by_id(question_id)
        if not question:
            await ctx.send(f"❌ **Question ID {question_id} not found!**")
            return
        
        # Delete from database
        success = db.delete_question(question_id)
        
        if success:
            await ctx.send(f"✅ **Question {question_id} deleted successfully!** (set to inactive)")
        else:
            await ctx.send("❌ **Failed to delete question.** Please try again.")
            
    except Exception as e:
        await ctx.send(f"❌ **Error:** {str(e)}")

@bot.command(name="reactivatequestion")
@commands.has_permissions(administrator=True)
async def reactivate_question(ctx: commands.Context, question_id: int):
    """Reactivate a deleted question"""
    if not db:
        await ctx.send("❌ **Database not available.** Cannot reactivate questions.")
        return
    
    try:
        # Check if question exists
        question = db.get_question_by_id(question_id)
        if not question:
            await ctx.send(f"❌ **Question ID {question_id} not found!**")
            return
        
        # Reactivate in database
        success = db.update_question(question_id, is_active=True)
        
        if success:
            await ctx.send(f"✅ **Question {question_id} reactivated successfully!**")
        else:
            await ctx.send("❌ **Failed to reactivate question.** Please try again.")
            
    except Exception as e:
        await ctx.send(f"❌ **Error:** {str(e)}")

@bot.command(name="quizstats")
@commands.has_permissions(administrator=True)
async def quiz_stats(ctx: commands.Context):
    """Show quiz statistics"""
    if not db:
        await ctx.send("❌ **Database not available.** Cannot show statistics.")
        return
    
    try:
        # Get question counts
        regular_questions = db.get_regular_questions()
        bonus_questions = db.get_bonus_questions()
        
        total_regular = len(regular_questions)
        total_bonus = len(bonus_questions)
        total_active = total_regular + total_bonus
        
        # Get all questions (including inactive) for total count
        all_questions = db.list_all_questions()
        total_all = len(all_questions)
        total_inactive = total_all - total_active
        
        stats_msg = f"📊 **Quiz Statistics**\n\n"
        stats_msg += f"🟢 **Active Questions:** {total_active}\n"
        stats_msg += f"📝 Regular: {total_regular}\n"
        stats_msg += f"⭐ Bonus: {total_bonus}\n"
        stats_msg += f"🔴 **Inactive Questions:** {total_inactive}\n"
        stats_msg += f"📋 **Total Questions:** {total_all}"
        
        await ctx.send(stats_msg)
        
    except Exception as e:
        await ctx.send(f"❌ **Error getting stats:** {str(e)}")

@bot.event
async def on_message(message: discord.Message):
    try:
        # Always process commands first
        await bot.process_commands(message)

        # Ignore bot messages
        if message.author.bot:
            return

        ch = message.channel
        state = quizzes.get(ch.id)
        if not state or not state.active or not state.accepting_answers:
            return

        # Allow answers to be milliseconds late (within 0.1 seconds)
        now = asyncio.get_event_loop().time()
        if now >= state.deadline + 0.1:  # Allow 100ms grace period
            return

        # One attempt per user per question
        if message.author in state.answered_users_for_q:
            return  # Don't react to duplicate attempts

        # Track participants
        state.participants.add(message.author)

        # Evaluate the answer
        q, answers, secs, pts = state.current_question_tuple
        content_norm = normalize(message.content)

        awarded = 0

        # Multi-phrase scoring for the "Name 1 of 3 main ways..." question - only 1 point max
        if "Name 1 of 3 main ways" in q:
            # Only award 1 point if any correct answer is found, regardless of how many
            for ans in answers:
                if normalize(ans) in content_norm:
                    awarded = pts
                    break
        else:
            # simple any-match for other questions
            for ans in answers:
                if normalize(ans) in content_norm or content_norm in normalize(ans):
                    awarded = pts
                    break

        # Mark user as attempted
        state.answered_users_for_q.add(message.author)

        # Store the answer for later reaction (after timer ends)
        if not hasattr(state, 'pending_reactions'):
            state.pending_reactions = []
        
        state.pending_reactions.append({
            'message': message,
            'awarded': awarded,
            'user': message.author
        })
    
    except Exception as e:
        print(f"Error in on_message: {e}")

@bot.event
async def on_ready():
    print(f"✅ OBX Quiz Bot is online as {bot.user}")
    if db:
        try:
            question_count = len(db.get_all_questions())
            print(f"📊 Database initialized with {question_count} questions")
        except Exception as e:
            print(f"⚠️ Database warning: {e}")
    else:
        print("⚠️ Running without database - using fallback questions")

@bot.event
async def on_error(event, *args, **kwargs):
    print(f"❌ Error in event {event}: {args} {kwargs}")

if __name__ == "__main__":
    try:
        print("🚀 Starting Obelisk Paradox Quiz Bot...")
        print(f"📝 Command prefix: {COMMAND_PREFIX}")
        print(f"🔑 Token status: {'✅ Set' if TOKEN and TOKEN != 'YOUR_BOT_TOKEN_HERE' else '❌ Not set'}")
        bot.run(TOKEN)
    except Exception as e:
        print(f"❌ Fatal error starting bot: {e}")
        sys.exit(1)
