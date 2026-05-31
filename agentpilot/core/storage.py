"""
Task storage engine - SQLite-based persistent storage for task plans and results.
任务存储引擎 - 基于SQLite的持久化存储，用于任务计划和执行结果。
"""

import json
import sqlite3
import os
from datetime import datetime, timezone
from typing import Optional, List


class TaskStorage:
    """
    SQLite-based task storage for persisting task plans, results, and history.
    """

    def __init__(self, db_path: str = "~/.agentpilot/tasks.db"):
        self.db_path = os.path.expanduser(db_path)
        self._ensure_dir()
        self._init_db()

    def _ensure_dir(self):
        """Ensure the database directory exists."""
        parent = os.path.dirname(self.db_path)
        if parent and not os.path.exists(parent):
            os.makedirs(parent, exist_ok=True)

    def _init_db(self):
        """Initialize the database schema."""
        with self._connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    plan_json TEXT,
                    result_json TEXT,
                    status TEXT DEFAULT 'pending',
                    tags TEXT DEFAULT '[]',
                    created_at TEXT,
                    completed_at TEXT,
                    duration REAL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS task_steps (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    step_id INTEGER NOT NULL,
                    step_type TEXT,
                    description TEXT,
                    command TEXT,
                    status TEXT DEFAULT 'pending',
                    output TEXT,
                    error TEXT,
                    duration REAL DEFAULT 0,
                    retry_attempt INTEGER DEFAULT 0,
                    FOREIGN KEY (task_id) REFERENCES tasks(id)
                );

                CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
                CREATE INDEX IF NOT EXISTS idx_tasks_created ON tasks(created_at);
                CREATE INDEX IF NOT EXISTS idx_steps_task ON task_steps(task_id);

                CREATE TABLE IF NOT EXISTS config (
                    key TEXT PRIMARY KEY,
                    value TEXT
                );
            """)

    def _connect(self) -> sqlite3.Connection:
        """Create a database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def save_task(self, task_id: str, title: str, description: str,
                  plan_json: str, tags: list = None) -> None:
        """Save a new task plan."""
        with self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO tasks
                   (id, title, description, plan_json, status, tags, created_at)
                   VALUES (?, ?, ?, ?, 'pending', ?, ?)""",
                (task_id, title, description, plan_json,
                 json.dumps(tags or []), datetime.now(timezone.utc).isoformat()),
            )

    def save_result(self, task_id: str, result_dict: dict) -> None:
        """Save task execution results."""
        with self._connect() as conn:
            conn.execute(
                """UPDATE tasks
                   SET result_json=?, status=?, completed_at=?, duration=?
                   WHERE id=?""",
                (json.dumps(result_dict), result_dict.get("status", "unknown"),
                 result_dict.get("end_time", ""), result_dict.get("total_duration", 0),
                 task_id),
            )

            # Save individual step results
            for step in result_dict.get("steps", []):
                conn.execute(
                    """INSERT OR REPLACE INTO task_steps
                       (task_id, step_id, step_type, description, command,
                        status, output, error, duration, retry_attempt)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (task_id, step["step_id"], step.get("step_type", ""),
                     step.get("description", ""), step.get("command", ""),
                     step.get("status", ""), step.get("output", ""),
                     step.get("error", ""), step.get("duration", 0),
                     step.get("retry_attempt", 0)),
                )

    def get_task(self, task_id: str) -> Optional[dict]:
        """Retrieve a task by ID."""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
            if row:
                return dict(row)
        return None

    def get_task_steps(self, task_id: str) -> List[dict]:
        """Retrieve all steps for a task."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM task_steps WHERE task_id=? ORDER BY step_id",
                (task_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def list_tasks(self, status: str = None, limit: int = 50,
                   offset: int = 0) -> List[dict]:
        """List tasks with optional filtering."""
        with self._connect() as conn:
            if status:
                rows = conn.execute(
                    "SELECT * FROM tasks WHERE status=? ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (status, limit, offset),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM tasks ORDER BY created_at DESC LIMIT ? OFFSET ?",
                    (limit, offset),
                ).fetchall()
            return [dict(r) for r in rows]

    def delete_task(self, task_id: str) -> bool:
        """Delete a task and its steps."""
        with self._connect() as conn:
            conn.execute("DELETE FROM task_steps WHERE task_id=?", (task_id,))
            cursor = conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
            return cursor.rowcount > 0

    def get_stats(self) -> dict:
        """Get task execution statistics."""
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
            success = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE status='success'"
            ).fetchone()[0]
            failed = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE status='failed'"
            ).fetchone()[0]
            partial = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE status='partial'"
            ).fetchone()[0]
            pending = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE status='pending'"
            ).fetchone()[0]

            avg_duration = conn.execute(
                "SELECT AVG(duration) FROM tasks WHERE duration > 0"
            ).fetchone()[0] or 0

            return {
                "total_tasks": total,
                "successful": success,
                "failed": failed,
                "partial": partial,
                "pending": pending,
                "success_rate": round(success / total * 100, 1) if total > 0 else 0,
                "avg_duration": round(avg_duration, 2),
            }

    def get_config(self, key: str, default: str = "") -> str:
        """Get a configuration value."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT value FROM config WHERE key=?", (key,)
            ).fetchone()
            return row["value"] if row else default

    def set_config(self, key: str, value: str) -> None:
        """Set a configuration value."""
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
                (key, value),
            )

    def cleanup_old_tasks(self, days: int = 30) -> int:
        """Remove tasks older than specified days."""
        with self._connect() as conn:
            cutoff = datetime.now(timezone.utc).isoformat()
            # Simple approach: delete tasks without recent activity
            cursor = conn.execute(
                "DELETE FROM tasks WHERE created_at < datetime('now', ?)",
                (f"-{days} days",),
            )
            return cursor.rowcount
