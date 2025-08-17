import sqlite3
import json
from typing import List, Tuple, Optional
import os

class QuizDatabase:
    def __init__(self, db_path: str = "quiz_questions.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create questions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_text TEXT NOT NULL,
                answers TEXT NOT NULL,  -- JSON array of acceptable answers
                time_limit INTEGER NOT NULL,
                points INTEGER NOT NULL,
                is_bonus BOOLEAN DEFAULT FALSE,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create quiz_history table for tracking quiz sessions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quiz_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                channel_id INTEGER NOT NULL,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ended_at TIMESTAMP,
                total_questions INTEGER DEFAULT 0,
                participants INTEGER DEFAULT 0
            )
        ''')
        
        # Create scores table for tracking individual scores
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_id INTEGER,
                user_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                score INTEGER DEFAULT 0,
                questions_answered INTEGER DEFAULT 0,
                correct_answers INTEGER DEFAULT 0,
                FOREIGN KEY (quiz_id) REFERENCES quiz_history (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Insert default questions if database is empty
        self.insert_default_questions()
    
    def insert_default_questions(self):
        """Insert the original questions if the database is empty"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if questions already exist
        cursor.execute("SELECT COUNT(*) FROM questions")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
        # Default questions from the original bot
        default_questions = [
            ("On which blockchain is Obelisk Paradox built?", ["solana"], 8, 1, False),
            ("What is the in-game currency called?", ["$obx", "obx"], 6, 1, False),
            ("What does PvP stand for?", ["player vs player" , "player v player", "player versus player"], 10, 1, False),
            ("Is Obelisk Paradox skill-based or idle gameplay?", ["skill-based", "skill based", "skill"], 12, 1, False),
            ("What type of battles allow you to wager $OBX?", ["pvp battles", "pvp", "player vs player battles", "player vs player", "player v player"], 12, 1, False),
            ("Who is the founder of The Obelisk Paradox?", ["belac", "belacosaur"], 10, 1, False),
            ("Name any 1 of 3 main ways you can you spend $OBX? (Hint: check FAQ)",
             ["gear upgrades", "upgrade gear", "upgrading gear", "gear upgrade", "upgrades gear", "upgraded gear", "climb ranks", "climbing ranks", "rank climbing", "climb rank", "climbed ranks", "unlock rewards", "unlocking rewards", "reward unlock", "unlocked rewards", "rewards unlock"], 20, 1, False),
            ("Where are all player actions recorded?", ["on-chain", "on chain", "on the blockchain", "the blockchain", "solana blockchain", "the solana blockchain"], 10, 1, False),
            ("What technology is used to make NFT storage cheaper?", ["compressed nfts", "cnfts", "compressed nft", "cnft", "a compressed nft"], 15, 1, False),
            ("What free item will players receive in the game? (Hint: check dev-logs)",
             ["nft", "an nft", "nft character", "an nft character", "character nft", "a free nft", "free nft", "free nft character", "a free free nft character"], 15, 1, False),
            ("Are marketplace trades in Obelisk Paradox on-chain or off-chain?", ["on-chain", "on chain"], 12, 1, False),
            ("In one word, what is the game genre of Obelisk Paradox?", ["arena", "rpg"], 12, 1, False),
            ("What kind of artist was recently onboarded full time? (Bonus: 2 points!)", ["sprite", "sprites", "sprite artist", "sprites artist", "a sprites artist", "a sprite artist"], 30, 2, True)
        ]
        
        for question, answers, time_limit, points, is_bonus in default_questions:
            cursor.execute('''
                INSERT INTO questions (question_text, answers, time_limit, points, is_bonus)
                VALUES (?, ?, ?, ?, ?)
            ''', (question, json.dumps(answers), time_limit, points, is_bonus))
        
        conn.commit()
        conn.close()
    
    def get_all_questions(self) -> List[Tuple]:
        """Get all active questions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT question_text, answers, time_limit, points, is_bonus 
            FROM questions 
            WHERE is_active = TRUE 
            ORDER BY is_bonus ASC, id ASC
        ''')
        
        questions = []
        for row in cursor.fetchall():
            question_text, answers_json, time_limit, points, is_bonus = row
            answers = json.loads(answers_json)
            questions.append((question_text, answers, time_limit, points))
        
        conn.close()
        return questions
    
    def get_regular_questions(self) -> List[Tuple]:
        """Get all active regular questions (non-bonus)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT question_text, answers, time_limit, points 
            FROM questions 
            WHERE is_active = TRUE AND is_bonus = FALSE
            ORDER BY id ASC
        ''')
        
        questions = []
        for row in cursor.fetchall():
            question_text, answers_json, time_limit, points = row
            answers = json.loads(answers_json)
            questions.append((question_text, answers, time_limit, points))
        
        conn.close()
        return questions
    
    def get_bonus_questions(self) -> List[Tuple]:
        """Get all active bonus questions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT question_text, answers, time_limit, points 
            FROM questions 
            WHERE is_active = TRUE AND is_bonus = TRUE
            ORDER BY id ASC
        ''')
        
        questions = []
        for row in cursor.fetchall():
            question_text, answers_json, time_limit, points = row
            answers = json.loads(answers_json)
            questions.append((question_text, answers, time_limit, points))
        
        conn.close()
        return questions
    
    def add_question(self, question_text: str, answers: List[str], time_limit: int, points: int, is_bonus: bool = False) -> bool:
        """Add a new question to the database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO questions (question_text, answers, time_limit, points, is_bonus)
                VALUES (?, ?, ?, ?, ?)
            ''', (question_text, json.dumps(answers), time_limit, points, is_bonus))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error adding question: {e}")
            return False
    
    def update_question(self, question_id: int, question_text: str = None, answers: List[str] = None, 
                       time_limit: int = None, points: int = None, is_bonus: bool = None) -> bool:
        """Update an existing question"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Build dynamic update query
            updates = []
            params = []
            
            if question_text is not None:
                updates.append("question_text = ?")
                params.append(question_text)
            
            if answers is not None:
                updates.append("answers = ?")
                params.append(json.dumps(answers))
            
            if time_limit is not None:
                updates.append("time_limit = ?")
                params.append(time_limit)
            
            if points is not None:
                updates.append("points = ?")
                params.append(points)
            
            if is_bonus is not None:
                updates.append("is_bonus = ?")
                params.append(is_bonus)
            
            if not updates:
                conn.close()
                return False
            
            updates.append("updated_at = CURRENT_TIMESTAMP")
            params.append(question_id)
            
            query = f"UPDATE questions SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error updating question: {e}")
            return False
    
    def delete_question(self, question_id: int) -> bool:
        """Soft delete a question by setting is_active to False"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE questions 
                SET is_active = FALSE, updated_at = CURRENT_TIMESTAMP 
                WHERE id = ?
            ''', (question_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error deleting question: {e}")
            return False
    
    def get_question_by_id(self, question_id: int) -> Optional[Tuple]:
        """Get a specific question by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, question_text, answers, time_limit, points, is_bonus, is_active
            FROM questions 
            WHERE id = ?
        ''', (question_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            question_id, question_text, answers_json, time_limit, points, is_bonus, is_active = row
            answers = json.loads(answers_json)
            return (question_id, question_text, answers, time_limit, points, is_bonus, is_active)
        
        return None
    
    def list_all_questions(self) -> List[Tuple]:
        """Get all questions with their IDs for management purposes"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, question_text, answers, time_limit, points, is_bonus, is_active
            FROM questions 
            ORDER BY is_bonus ASC, id ASC
        ''')
        
        questions = []
        for row in cursor.fetchall():
            question_id, question_text, answers_json, time_limit, points, is_bonus, is_active = row
            answers = json.loads(answers_json)
            status = "🟢 Active" if is_active else "🔴 Inactive"
            bonus = "⭐ Bonus" if is_bonus else "📝 Regular"
            questions.append((question_id, question_text, answers, time_limit, points, bonus, status))
        
        conn.close()
        return questions
    
    def start_quiz_session(self, channel_id: int) -> int:
        """Start a new quiz session and return the session ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO quiz_history (channel_id, started_at)
            VALUES (?, CURRENT_TIMESTAMP)
        ''', (channel_id,))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return session_id
    
    def end_quiz_session(self, session_id: int, total_questions: int, participants: int):
        """End a quiz session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE quiz_history 
            SET ended_at = CURRENT_TIMESTAMP, total_questions = ?, participants = ?
            WHERE id = ?
        ''', (total_questions, participants, session_id))
        
        conn.commit()
        conn.close()
    
    def record_score(self, session_id: int, user_id: int, username: str, score: int, 
                    questions_answered: int, correct_answers: int):
        """Record a user's score for a quiz session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO scores (quiz_id, user_id, username, score, questions_answered, correct_answers)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (session_id, user_id, username, score, questions_answered, correct_answers))
        
        conn.commit()
        conn.close()
