import sqlite3
import json
from pathlib import Path

DB_NAME = Path(__file__).resolve().with_name("study_assistant_recovered.db")


# ---------------- DATABASE CONNECTION ----------------

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ---------------- CREATE DATABASE ----------------

def create_database():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            FOREIGN KEY (conversation_id)
            REFERENCES conversations(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS generated_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_name TEXT NOT NULL,
            note_type TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity_type TEXT NOT NULL,
            event_key TEXT UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_type TEXT NOT NULL,
            source_name TEXT NOT NULL,
            source_hash TEXT NOT NULL,
            settings_json TEXT NOT NULL,
            questions_json TEXT NOT NULL,
            score INTEGER,
            total_questions INTEGER,
            completed INTEGER NOT NULL DEFAULT 0,
            retake_of_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# ---------------- CREATE CONVERSATION ----------------

def create_conversation(title):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO conversations (title) VALUES (?)",
        (title,)
    )

    conversation_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return conversation_id


# ---------------- RENAME CONVERSATION ----------------

def rename_conversation(conversation_id, new_title):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE conversations SET title = ? WHERE id = ?",
        (new_title, conversation_id)
    )

    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()

    return updated


# Keep your existing function working
def update_conversation_title(conversation_id, title):

    return rename_conversation(conversation_id, title)


# ---------------- DELETE CONVERSATION ----------------

def delete_conversation(conversation_id):

    conn = get_connection()
    cursor = conn.cursor()

    # Delete associated messages first
    cursor.execute(
        "DELETE FROM messages WHERE conversation_id = ?",
        (conversation_id,)
    )

    # Delete conversation
    cursor.execute(
        "DELETE FROM conversations WHERE id = ?",
        (conversation_id,)
    )

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted


# ---------------- CLEAR CONVERSATION ----------------

def clear_conversation(conversation_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM messages WHERE conversation_id = ?",
        (conversation_id,)
    )

    deleted_count = cursor.rowcount

    conn.commit()
    conn.close()

    return deleted_count


# ---------------- SAVE MESSAGE ----------------

def save_message(conversation_id, role, content):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO messages
        (conversation_id, role, content)
        VALUES (?, ?, ?)
    """, (conversation_id, role, content))

    conn.commit()
    conn.close()


# ---------------- GET CONVERSATIONS ----------------

def get_conversations():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM conversations ORDER BY id DESC"
    )

    conversations = cursor.fetchall()

    conn.close()

    return conversations


# ---------------- GET MESSAGES ----------------

def get_messages(conversation_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, content
        FROM messages
        WHERE conversation_id = ?
        ORDER BY id ASC
    """, (conversation_id,))

    messages = cursor.fetchall()

    conn.close()

    return messages


# ---------------- GENERATED NOTES HISTORY ----------------

def save_generated_notes(source_name, note_type, content):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO generated_notes (source_name, note_type, content)
        VALUES (?, ?, ?)
    """, (source_name, note_type, content))

    note_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return note_id


def get_generated_notes():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, source_name, note_type, content, created_at
        FROM generated_notes
        ORDER BY id DESC
    """)

    notes = cursor.fetchall()
    conn.close()

    return notes


# ---------------- STUDY PROGRESS ----------------

def log_study_activity(activity_type, event_key=None):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO study_activity (activity_type, event_key)
        VALUES (?, ?)
    """, (activity_type, event_key))

    recorded = cursor.rowcount > 0
    conn.commit()
    conn.close()

    return recorded


def get_study_activity_counts(today_only=False):

    conn = get_connection()
    cursor = conn.cursor()

    if today_only:
        cursor.execute("""
            SELECT activity_type, COUNT(*)
            FROM study_activity
            WHERE date(created_at, 'localtime') = date('now', 'localtime')
            GROUP BY activity_type
        """)
    else:
        cursor.execute("""
            SELECT activity_type, COUNT(*)
            FROM study_activity
            GROUP BY activity_type
        """)

    counts = dict(cursor.fetchall())
    conn.close()

    counts["total"] = sum(counts.values())
    counts["quizzes_completed"] = counts.get("quiz_completed", 0)
    return counts


# ---------------- QUIZ HISTORY ----------------

def save_quiz_history(
    quiz_type,
    source_name,
    source_hash,
    settings,
    questions,
    retake_of_id=None,
):

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO quiz_history (
            quiz_type, source_name, source_hash, settings_json,
            questions_json, retake_of_id
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, (
        quiz_type,
        source_name,
        source_hash,
        json.dumps(settings, ensure_ascii=False),
        json.dumps(questions, ensure_ascii=False),
        retake_of_id,
    ))
    quiz_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return quiz_id


def complete_quiz_history(quiz_id, score, total_questions):

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE quiz_history
        SET score = ?, total_questions = ?, completed = 1
        WHERE id = ?
    """, (score, total_questions, quiz_id))
    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return updated


def _quiz_record_from_row(row):
    if row is None:
        return None

    return {
        "id": row[0],
        "quiz_type": row[1],
        "source_name": row[2],
        "source_hash": row[3],
        "settings": json.loads(row[4]),
        "questions": json.loads(row[5]),
        "score": row[6],
        "total_questions": row[7],
        "completed": bool(row[8]),
        "retake_of_id": row[9],
        "created_at": row[10],
    }


def get_quiz_history():

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, quiz_type, source_name, source_hash, settings_json,
               questions_json, score, total_questions, completed,
               retake_of_id, created_at
        FROM quiz_history
        ORDER BY id DESC
    """)
    records = [_quiz_record_from_row(row) for row in cursor.fetchall()]
    conn.close()
    return records


def get_quiz_record(quiz_id):

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, quiz_type, source_name, source_hash, settings_json,
               questions_json, score, total_questions, completed,
               retake_of_id, created_at
        FROM quiz_history
        WHERE id = ?
    """, (quiz_id,))
    record = _quiz_record_from_row(cursor.fetchone())
    conn.close()
    return record


def get_prior_quiz_questions(quiz_type, source_hash, limit=40):

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT questions_json
        FROM quiz_history
        WHERE quiz_type = ? AND source_hash = ?
        ORDER BY id DESC
        LIMIT ?
    """, (quiz_type, source_hash, limit))

    prior_questions = []
    for (questions_json,) in cursor.fetchall():
        prior_questions.extend(json.loads(questions_json))

    conn.close()
    return prior_questions


# Initialize database
create_database()
