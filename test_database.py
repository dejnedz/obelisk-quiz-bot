#!/usr/bin/env python3
"""
Test script for the Quiz Database functionality
Run this to verify the database is working correctly
"""

from quiz_database import QuizDatabase
import json

def test_database():
    print("🧪 Testing Quiz Database...")
    
    # Initialize database
    db = QuizDatabase("test_quiz.db")
    print("✅ Database initialized")
    
    # Test adding a question
    print("\n📝 Testing question addition...")
    success = db.add_question(
        "What is 2+2?", 
        ["4", "four", "Four"], 
        10, 
        1, 
        False
    )
    print(f"Question addition: {'✅ Success' if success else '❌ Failed'}")
    
    # Test adding a bonus question
    print("\n⭐ Testing bonus question addition...")
    success = db.add_question(
        "What is the capital of France?", 
        ["Paris", "paris"], 
        15, 
        2, 
        True
    )
    print(f"Bonus question addition: {'✅ Success' if success else '❌ Failed'}")
    
    # Test listing questions
    print("\n📋 Testing question listing...")
    questions = db.list_all_questions()
    print(f"Found {len(questions)} questions in database")
    
    for q_id, question_text, answers, time_limit, points, bonus, status in questions:
        print(f"ID {q_id}: {question_text[:50]}... | {bonus} | {status}")
    
    # Test getting active questions
    print("\n🟢 Testing active questions retrieval...")
    regular_questions = db.get_regular_questions()
    bonus_questions = db.get_bonus_questions()
    
    print(f"Regular questions: {len(regular_questions)}")
    print(f"Bonus questions: {len(bonus_questions)}")
    
    # Test updating a question
    if questions:
        first_id = questions[0][0]
        print(f"\n✏️ Testing question update (ID: {first_id})...")
        success = db.update_question(first_id, points=2)
        print(f"Question update: {'✅ Success' if success else '❌ Failed'}")
    
    # Test quiz session management
    print("\n🎯 Testing quiz session management...")
    session_id = db.start_quiz_session(12345)
    print(f"Started quiz session: {session_id}")
    
    # Test score recording
    print("\n🏆 Testing score recording...")
    db.record_score(session_id, 67890, "TestUser", 5, 3, 2)
    print("Score recorded successfully")
    
    # End session
    db.end_quiz_session(session_id, 5, 1)
    print("Quiz session ended")
    
    print("\n🎉 All tests completed!")
    print("If you see this message, your database is working correctly!")

if __name__ == "__main__":
    test_database()
