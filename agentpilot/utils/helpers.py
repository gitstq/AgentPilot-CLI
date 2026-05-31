"""
Utility functions for AgentPilot.
"""

import os
import sys
import time
import uuid
import json
from datetime import datetime, timezone
from typing import Optional


def generate_task_id() -> str:
    """Generate a unique short task ID."""
    return str(uuid.uuid4())[:8]


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human-readable string."""
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    else:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.0f}s"


def truncate(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to max_length with suffix."""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def safe_json_loads(text: str, default=None):
    """Safely parse JSON string."""
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return default


def get_timestamp() -> str:
    """Get current UTC timestamp in ISO format."""
    return datetime.now(timezone.utc).isoformat()


def resolve_path(path: str, base_dir: str = ".") -> str:
    """Resolve a path relative to base directory."""
    path = os.path.expanduser(path)
    if not os.path.isabs(path):
        path = os.path.join(base_dir, path)
    return os.path.abspath(path)


def check_command_available(command: str) -> bool:
    """Check if a command is available on the system."""
    import subprocess
    try:
        result = subprocess.run(
            ["which", command],
            capture_output=True,
            timeout=5,
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def estimate_step_risk(step_type: str, command: str = "") -> str:
    """Estimate risk level of a step based on type and command."""
    high_risk_keywords = [
        "rm -rf", "delete", "drop", "truncate", "format",
        "shutdown", "reboot", "kill -9", "force",
    ]
    medium_risk_keywords = [
        "write", "create", "modify", "update", "push",
        "deploy", "install", "build", "compile",
    ]

    cmd_lower = (command or "").lower()
    for kw in high_risk_keywords:
        if kw in cmd_lower:
            return "high"
    for kw in medium_risk_keywords:
        if kw in cmd_lower:
            return "medium"
    return "low"


class ProgressTracker:
    """Simple progress tracker for task execution."""

    def __init__(self, total_steps: int):
        self.total = total_steps
        self.completed = 0
        self.failed = 0
        self.start_time = time.time()
        self._step_times = []

    def step_complete(self, success: bool = True):
        """Record a step completion."""
        self.completed += 1
        if not success:
            self.failed += 1
        self._step_times.append(time.time())

    def get_progress(self) -> dict:
        """Get current progress information."""
        elapsed = time.time() - self.start_time
        remaining_steps = self.total - self.completed
        avg_step_time = elapsed / self.completed if self.completed > 0 else 0
        estimated_remaining = avg_step_time * remaining_steps

        return {
            "total": self.total,
            "completed": self.completed,
            "failed": self.failed,
            "remaining": remaining_steps,
            "elapsed": elapsed,
            "avg_step_time": avg_step_time,
            "estimated_remaining": estimated_remaining,
            "percent": round(self.completed / self.total * 100, 1) if self.total > 0 else 0,
        }
