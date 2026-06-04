"""
训练会话持久化 — 使用 SQLite 存储训练记录
"""
import sqlite3
import time
import uuid
from datetime import datetime
from typing import List, Optional

from bishe_project.data.workout_record import ExerciseRecord, WorkoutSession


class SessionManager:
    def __init__(self, db_path='workout_history.db'):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        cursor = self.conn.cursor()
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                start_time REAL NOT NULL,
                end_time REAL NOT NULL,
                duration_seconds REAL NOT NULL,
                total_reps INTEGER NOT NULL,
                avg_form_score REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS exercise_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                exercise_key TEXT NOT NULL,
                exercise_name TEXT NOT NULL,
                rep_count INTEGER NOT NULL,
                form_score REAL NOT NULL,
                timestamp REAL NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            );
        """)
        self.conn.commit()

    def create_session(self) -> WorkoutSession:
        """创建新的训练会话"""
        session = WorkoutSession(
            session_id=str(uuid.uuid4())[:8],
            start_time=time.time(),
        )
        return session

    def save_session(self, session: WorkoutSession):
        """保存训练会话到数据库"""
        session.end_time = time.time()
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO sessions
            (session_id, start_time, end_time, duration_seconds, total_reps, avg_form_score)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            session.session_id,
            session.start_time,
            session.end_time,
            session.duration_seconds,
            session.total_reps,
            session.avg_form_score,
        ))
        for ex in session.exercises:
            cursor.execute("""
                INSERT INTO exercise_records
                (session_id, exercise_key, exercise_name, rep_count, form_score, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                session.session_id,
                ex.exercise_key,
                ex.exercise_name,
                ex.rep_count,
                ex.form_score,
                ex.timestamp,
            ))
        self.conn.commit()

    def get_sessions(self, limit=20) -> List[dict]:
        """获取最近的训练会话"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM sessions ORDER BY start_time DESC LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def get_session_records(self, session_id: str) -> List[dict]:
        """获取某次会话的动作记录"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM exercise_records WHERE session_id = ?
            ORDER BY timestamp
        """, (session_id,))
        return [dict(row) for row in cursor.fetchall()]

    def get_exercise_stats(self, exercise_key: Optional[str] = None) -> dict:
        """获取动作统计"""
        cursor = self.conn.cursor()
        if exercise_key:
            cursor.execute("""
                SELECT exercise_key, exercise_name,
                       SUM(rep_count) as total_reps,
                       AVG(form_score) as avg_score,
                       COUNT(*) as session_count
                FROM exercise_records
                WHERE exercise_key = ?
                GROUP BY exercise_key
            """, (exercise_key,))
        else:
            cursor.execute("""
                SELECT exercise_key, exercise_name,
                       SUM(rep_count) as total_reps,
                       AVG(form_score) as avg_score,
                       COUNT(*) as session_count
                FROM exercise_records
                GROUP BY exercise_key
                ORDER BY total_reps DESC
            """)
        return [dict(row) for row in cursor.fetchall()]

    def close(self):
        self.conn.close()
