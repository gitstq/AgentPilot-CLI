"""
Task execution engine - Executes task plans step by step with retry, timeout, and error handling.
任务执行引擎 - 逐步执行任务计划，支持重试、超时和错误处理。
"""

import os
import sys
import subprocess
import time
import signal
import glob as glob_module
from datetime import datetime, timezone
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Callable

from .decomposer import TaskPlan, TaskStep, StepType


class StepStatus(Enum):
    """Execution status of a task step."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    TIMEOUT = "timeout"
    RETRYING = "retrying"


@dataclass
class StepResult:
    """Result of a single step execution."""
    step_id: int
    status: StepStatus
    output: str = ""
    error: str = ""
    start_time: str = ""
    end_time: str = ""
    duration: float = 0.0
    retry_attempt: int = 0
    exit_code: int = 0

    def to_dict(self) -> dict:
        return {
            "step_id": self.step_id,
            "status": self.status.value,
            "output": self.output[:2000],
            "error": self.error[:1000],
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": round(self.duration, 3),
            "retry_attempt": self.retry_attempt,
            "exit_code": self.exit_code,
        }


@dataclass
class TaskResult:
    """Result of a complete task execution."""
    task_id: str
    status: str = "pending"  # "success", "partial", "failed"
    steps: list = field(default_factory=list)
    total_steps: int = 0
    successful_steps: int = 0
    failed_steps: int = 0
    skipped_steps: int = 0
    start_time: str = ""
    end_time: str = ""
    total_duration: float = 0.0
    summary: str = ""

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "status": self.status,
            "total_steps": self.total_steps,
            "successful_steps": self.successful_steps,
            "failed_steps": self.failed_steps,
            "skipped_steps": self.skipped_steps,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "total_duration": round(self.total_duration, 3),
            "summary": self.summary,
            "steps": [s.to_dict() for s in self.steps],
        }


class ToolExecutor:
    """Executes individual tool operations based on step type."""

    def __init__(self, working_dir: str = ".", timeout: int = 300):
        self.working_dir = os.path.abspath(working_dir)
        self.default_timeout = timeout

    def execute(self, step: TaskStep) -> StepResult:
        """Execute a single task step."""
        start = datetime.now(timezone.utc)
        result = StepResult(
            step_id=step.step_id,
            status=StepStatus.PENDING,
            start_time=start.isoformat(),
        )

        try:
            executor_map = {
                StepType.SHELL_EXEC: self._exec_shell,
                StepType.FILE_READ: self._exec_file_read,
                StepType.FILE_WRITE: self._exec_file_write,
                StepType.FILE_DELETE: self._exec_file_delete,
                StepType.GIT_OPERATION: self._exec_git,
                StepType.CODE_SEARCH: self._exec_code_search,
                StepType.HTTP_REQUEST: self._exec_http,
                StepType.FILE_SEARCH: self._exec_file_search,
                StepType.DIRECTORY_LIST: self._exec_directory_list,
                StepType.CONDITION_CHECK: self._exec_condition_check,
                StepType.CUSTOM: self._exec_custom,
            }

            executor = executor_map.get(step.step_type, self._exec_custom)
            output, exit_code = executor(step)

            result.status = StepStatus.SUCCESS
            result.output = output
            result.exit_code = exit_code

        except subprocess.TimeoutExpired:
            result.status = StepStatus.TIMEOUT
            result.error = f"Step timed out after {step.timeout}s"
        except FileNotFoundError as e:
            result.status = StepStatus.FAILED
            result.error = f"File not found: {e}"
        except PermissionError as e:
            result.status = StepStatus.FAILED
            result.error = f"Permission denied: {e}"
        except Exception as e:
            result.status = StepStatus.FAILED
            result.error = str(e)[:500]

        end = datetime.now(timezone.utc)
        result.end_time = end.isoformat()
        result.duration = (end - start).total_seconds()
        return result

    def _exec_shell(self, step: TaskStep) -> tuple:
        """Execute a shell command."""
        cmd = step.command or step.args.get("command", "")
        if not cmd:
            return "No command specified", 1

        timeout = step.timeout or self.default_timeout
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=self.working_dir,
            env={**os.environ},
        )

        output = result.stdout
        if result.stderr:
            output += f"\n[stderr] {result.stderr}"
        return output.strip(), result.returncode

    def _exec_file_read(self, step: TaskStep) -> tuple:
        """Read file contents."""
        filepath = step.command or step.args.get("path", "")
        if not filepath:
            return "No file path specified", 1

        filepath = os.path.expanduser(filepath)
        if not os.path.isabs(filepath):
            filepath = os.path.join(self.working_dir, filepath)

        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        if os.path.isdir(filepath):
            entries = os.listdir(filepath)
            return "\n".join(entries), 0

        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        # Truncate large files
        max_lines = 500
        lines = content.split("\n")
        if len(lines) > max_lines:
            content = "\n".join(lines[:max_lines])
            content += f"\n\n... [Truncated: showing {max_lines} of {len(lines)} lines]"

        return content, 0

    def _exec_file_write(self, step: TaskStep) -> tuple:
        """Write content to a file."""
        filepath = step.command or step.args.get("path", "")
        content = step.args.get("content", "")

        if not filepath:
            return "No file path specified", 1

        filepath = os.path.expanduser(filepath)
        if not os.path.isabs(filepath):
            filepath = os.path.join(self.working_dir, filepath)

        # Create parent directories if needed
        parent = os.path.dirname(filepath)
        if parent and not os.path.exists(parent):
            os.makedirs(parent, exist_ok=True)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return f"Successfully wrote to {filepath}", 0

    def _exec_file_delete(self, step: TaskStep) -> tuple:
        """Delete a file."""
        filepath = step.command or step.args.get("path", "")

        if not filepath:
            return "No file path specified", 1

        filepath = os.path.expanduser(filepath)
        if not os.path.isabs(filepath):
            filepath = os.path.join(self.working_dir, filepath)

        if os.path.exists(filepath):
            os.remove(filepath)
            return f"Successfully deleted {filepath}", 0
        return f"File not found: {filepath}", 1

    def _exec_git(self, step: TaskStep) -> tuple:
        """Execute a git operation."""
        cmd = step.command or step.args.get("command", "git status")
        if not cmd.startswith("git"):
            cmd = f"git {cmd}"

        return self._exec_shell(TaskStep(
            step_id=step.step_id,
            step_type=StepType.SHELL_EXEC,
            description=step.description,
            command=cmd,
            timeout=step.timeout,
        ))

    def _exec_code_search(self, step: TaskStep) -> tuple:
        """Search for code patterns using grep."""
        pattern = step.command or step.args.get("pattern", "")
        search_dir = step.args.get("directory", self.working_dir)

        if not pattern:
            return "No search pattern specified", 1

        # Use ripgrep if available, fall back to grep
        try:
            result = subprocess.run(
                ["grep", "-rn", "--include=*.py", "--include=*.js", "--include=*.ts",
                 "--include=*.go", "--include=*.rs", "--include=*.java", pattern, search_dir],
                capture_output=True, text=True, timeout=60, cwd=self.working_dir,
            )
        except FileNotFoundError:
            result = subprocess.run(
                ["grep", "-rn", pattern, search_dir],
                capture_output=True, text=True, timeout=60, cwd=self.working_dir,
            )

        output = result.stdout if result.stdout else "No matches found"
        return output.strip(), result.returncode

    def _exec_http(self, step: TaskStep) -> tuple:
        """Make an HTTP request using curl."""
        url = step.command or step.args.get("url", "")
        method = step.args.get("method", "GET")

        if not url:
            return "No URL specified", 1

        cmd = f"curl -s -X {method} -L --max-time 30 '{url}'"
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=35,
            cwd=self.working_dir,
        )
        return result.stdout[:5000] if result.stdout else "No response", result.returncode

    def _exec_file_search(self, step: TaskStep) -> tuple:
        """Search for files matching a pattern."""
        pattern = step.command or step.args.get("pattern", "*")
        search_dir = step.args.get("directory", self.working_dir)

        matches = glob_module.glob(os.path.join(search_dir, pattern), recursive=True)
        if not matches:
            matches = glob_module.glob(os.path.join(search_dir, "**", pattern), recursive=True)

        output = "\n".join(matches[:100]) if matches else "No files found"
        return output, 0

    def _exec_directory_list(self, step: TaskStep) -> tuple:
        """List directory contents."""
        dirpath = step.command or step.args.get("path", ".")
        show_hidden = step.args.get("hidden", False)

        dirpath = os.path.expanduser(dirpath)
        if not os.path.isabs(dirpath):
            dirpath = os.path.join(self.working_dir, dirpath)

        if not os.path.exists(dirpath):
            raise FileNotFoundError(f"Directory not found: {dirpath}")

        entries = []
        for entry in sorted(os.listdir(dirpath)):
            if not show_hidden and entry.startswith("."):
                continue
            full_path = os.path.join(dirpath, entry)
            entry_type = "DIR " if os.path.isdir(full_path) else "FILE"
            entries.append(f"  [{entry_type}] {entry}")

        output = f"Directory: {dirpath}\n{'─' * 50}\n" + "\n".join(entries)
        return output, 0

    def _exec_condition_check(self, step: TaskStep) -> tuple:
        """Check a condition."""
        condition = step.command or step.args.get("condition", "")
        if not condition:
            return "No condition specified", 1

        # Simple condition evaluation
        try:
            if os.path.exists(condition):
                return f"Condition met: {condition} exists", 0
            result = subprocess.run(
                condition, shell=True, capture_output=True, text=True, timeout=30,
                cwd=self.working_dir,
            )
            if result.returncode == 0:
                return f"Condition met: {condition}", 0
            return f"Condition not met: {condition} (exit code: {result.returncode})", 1
        except Exception as e:
            return f"Condition check error: {e}", 1

    def _exec_custom(self, step: TaskStep) -> tuple:
        """Execute a custom step."""
        return self._exec_shell(step)


class TaskEngine:
    """
    Main task execution engine.
    Orchestrates the execution of task plans with retry, timeout, and progress tracking.
    """

    def __init__(
        self,
        working_dir: str = ".",
        default_timeout: int = 300,
        max_retries: int = 2,
        on_step_start: Optional[Callable] = None,
        on_step_complete: Optional[Callable] = None,
        on_step_error: Optional[Callable] = None,
    ):
        self.working_dir = working_dir
        self.default_timeout = default_timeout
        self.max_retries = max_retries
        self.executor = ToolExecutor(working_dir, default_timeout)
        self.on_step_start = on_step_start
        self.on_step_complete = on_step_complete
        self.on_step_error = on_step_error
        self._cancelled = False

    def cancel(self):
        """Cancel the current task execution."""
        self._cancelled = True

    def execute(self, plan: TaskPlan) -> TaskResult:
        """
        Execute a complete task plan.

        Args:
            plan: The task plan to execute.

        Returns:
            A TaskResult with execution details.
        """
        start_time = datetime.now(timezone.utc)
        result = TaskResult(
            task_id=plan.task_id,
            total_steps=len(plan.steps),
            start_time=start_time.isoformat(),
        )

        for step in plan.steps:
            if self._cancelled:
                step_result = StepResult(
                    step_id=step.step_id,
                    status=StepStatus.SKIPPED,
                    start_time=datetime.now(timezone.utc).isoformat(),
                    end_time=datetime.now(timezone.utc).isoformat(),
                    error="Task cancelled by user",
                )
                result.steps.append(step_result)
                result.skipped_steps += 1
                continue

            # Notify step start
            if self.on_step_start:
                self.on_step_start(step)

            # Execute with retries
            step_result = self._execute_with_retry(step)
            result.steps.append(step_result)

            # Notify step completion
            if step_result.status == StepStatus.SUCCESS:
                result.successful_steps += 1
                if self.on_step_complete:
                    self.on_step_complete(step, step_result)
            else:
                result.failed_steps += 1
                if self.on_step_error:
                    self.on_step_error(step, step_result)

        end_time = datetime.now(timezone.utc)
        result.end_time = end_time.isoformat()
        result.total_duration = (end_time - start_time).total_seconds()

        # Determine overall status
        if result.failed_steps == 0:
            result.status = "success"
            result.summary = f"All {result.total_steps} steps completed successfully."
        elif result.successful_steps > 0:
            result.status = "partial"
            result.summary = (
                f"Partial success: {result.successful_steps}/{result.total_steps} steps succeeded, "
                f"{result.failed_steps} failed."
            )
        else:
            result.status = "failed"
            result.summary = f"All {result.total_steps} steps failed."

        return result

    def _execute_with_retry(self, step: TaskStep) -> StepResult:
        """Execute a step with retry logic."""
        last_result = None

        for attempt in range(1, step.retry_count + 1):
            if self._cancelled:
                return StepResult(
                    step_id=step.step_id,
                    status=StepStatus.SKIPPED,
                    start_time=datetime.now(timezone.utc).isoformat(),
                    end_time=datetime.now(timezone.utc).isoformat(),
                    error="Task cancelled",
                )

            result = self.executor.execute(step)
            result.retry_attempt = attempt

            if result.status == StepStatus.SUCCESS:
                return result

            last_result = result

            # Don't retry on high-risk operations or if no more retries
            if attempt >= step.retry_count:
                break

            # Brief pause before retry
            time.sleep(1)

        return last_result

    def dry_run(self, plan: TaskPlan) -> list:
        """
        Perform a dry run of the task plan without actually executing.

        Returns a list of what would be executed.
        """
        results = []
        for step in plan.steps:
            results.append({
                "step_id": step.step_id,
                "type": step.step_type.value,
                "description": step.description,
                "command": step.command or "(inferred from context)",
                "risk_level": step.risk_level,
                "timeout": step.timeout,
                "retries": step.retry_count,
            })
        return results
