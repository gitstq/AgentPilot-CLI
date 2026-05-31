"""
Task decomposition engine - Parses natural language task descriptions into executable steps.
任务拆解引擎 - 将自然语言任务描述解析为可执行步骤。
"""

import re
import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class StepType(Enum):
    """Task step type enumeration."""
    FILE_READ = "file_read"
    FILE_WRITE = "file_write"
    FILE_DELETE = "file_delete"
    SHELL_EXEC = "shell_exec"
    GIT_OPERATION = "git_operation"
    CODE_SEARCH = "code_search"
    HTTP_REQUEST = "http_request"
    FILE_SEARCH = "file_search"
    DIRECTORY_LIST = "directory_list"
    CONDITION_CHECK = "condition_check"
    CUSTOM = "custom"


@dataclass
class TaskStep:
    """Represents a single executable step in a task plan."""
    step_id: int
    step_type: StepType
    description: str
    command: str = ""
    args: dict = field(default_factory=dict)
    depends_on: list = field(default_factory=list)
    timeout: int = 300
    retry_count: int = 1
    expected_output: str = ""
    risk_level: str = "low"  # low, medium, high

    def to_dict(self) -> dict:
        return {
            "step_id": self.step_id,
            "step_type": self.step_type.value,
            "description": self.description,
            "command": self.command,
            "args": self.args,
            "depends_on": self.depends_on,
            "timeout": self.timeout,
            "retry_count": self.retry_count,
            "expected_output": self.expected_output,
            "risk_level": self.risk_level,
        }


@dataclass
class TaskPlan:
    """Represents a complete task execution plan."""
    task_id: str
    title: str
    description: str
    steps: list = field(default_factory=list)
    created_at: str = ""
    tags: list = field(default_factory=list)

    def add_step(self, step: TaskStep):
        self.steps.append(step)

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "steps": [s.to_dict() for s in self.steps],
            "created_at": self.created_at,
            "tags": self.tags,
        }


class TaskDecomposer:
    """
    Intelligent task decomposition engine.
    Parses natural language task descriptions into structured, executable step sequences.
    """

    # Keyword patterns for task type detection
    PATTERNS = {
        StepType.FILE_READ: [
            r"(read|view|show|display|cat|open)\s+(?:the\s+)?(?:file\s+)?[`']?([\w./\-]+)[`']?",
            r"(what'?s?\s+in|content\s+of)\s+[`']?([\w./\-]+)[`']?",
        ],
        StepType.FILE_WRITE: [
            r"(write|create|save|generate|output)\s+(?:a\s+)?(?:file\s+)?(?:to\s+)?[`']?([\w./\-]+)[`']?",
            r"(create|make|generate)\s+(?:a\s+)?(?:new\s+)?(?:\w+\s+)?file\s+[`']?([\w./\-]+)[`']?",
        ],
        StepType.FILE_DELETE: [
            r"(delete|remove|rm|clean)\s+(?:the\s+)?(?:file\s+)?[`']?([\w./\-]+)[`']?",
        ],
        StepType.SHELL_EXEC: [
            r"(run|execute)\s+(?:the\s+)?(?:command|script)\s+[`']([^`']+)[`']",
            r"(install|pip|npm|brew|cargo)\s+",
            r"(build|compile|make)\s+(?:the\s+)?(?:project|app|code)",
        ],
        StepType.GIT_OPERATION: [
            r"(git\s+(?:commit|push|pull|clone|checkout|branch|merge|status|log|add|diff|init))",
            r"(commit|push|pull)\s+(?:the\s+)?(?:changes|code|to)",
        ],
        StepType.CODE_SEARCH: [
            r"(search|find|grep|look\s+for)\s+(?:for\s+)?[`']?([^`']+)[`']?\s+(?:in|within|inside)",
            r"(find\s+(?:all|where))\s+[`']?([^`']+)[`']?",
        ],
        StepType.HTTP_REQUEST: [
            r"(fetch|download|curl|wget|request|http|api)\s+",
            r"(send|post|get|put)\s+(?:a\s+)?(?:request|to)",
        ],
        StepType.FILE_SEARCH: [
            r"(find|locate|search)\s+(?:for\s+)?(?:files?|directories?)\s+(?:named|matching|with)",
            r"(list|show)\s+(?:all\s+)?(?:files?|directories?)\s+(?:in|under|within)",
        ],
        StepType.DIRECTORY_LIST: [
            r"(list|ls|dir|show)\s+(?:the\s+)?(?:contents?\s+)?(?:of\s+)?[`']?([\w./\-]+)[`']?",
        ],
    }

    # Complex task templates for multi-step decomposition
    TASK_TEMPLATES = {
        "project_init": {
            "keywords": ["new project", "initialize project", "create project", "setup project", "init project"],
            "steps": [
                {"type": StepType.DIRECTORY_LIST, "desc": "Check current directory structure"},
                {"type": StepType.SHELL_EXEC, "desc": "Initialize project scaffold"},
                {"type": StepType.FILE_WRITE, "desc": "Create configuration files"},
                {"type": StepType.FILE_WRITE, "desc": "Create README documentation"},
                {"type": StepType.SHELL_EXEC, "desc": "Initialize version control"},
            ],
        },
        "code_analysis": {
            "keywords": ["analyze code", "code review", "check code", "inspect code", "audit code"],
            "steps": [
                {"type": StepType.DIRECTORY_LIST, "desc": "List project structure"},
                {"type": StepType.FILE_SEARCH, "desc": "Find source files"},
                {"type": StepType.FILE_READ, "desc": "Read key source files"},
                {"type": StepType.CODE_SEARCH, "desc": "Search for patterns and issues"},
                {"type": StepType.SHELL_EXEC, "desc": "Run static analysis tools"},
            ],
        },
        "deploy": {
            "keywords": ["deploy", "publish", "release", "ship"],
            "steps": [
                {"type": StepType.CONDITION_CHECK, "desc": "Verify build environment"},
                {"type": StepType.SHELL_EXEC, "desc": "Run test suite"},
                {"type": StepType.SHELL_EXEC, "desc": "Build project artifacts"},
                {"type": StepType.GIT_OPERATION, "desc": "Tag release version"},
                {"type": StepType.SHELL_EXEC, "desc": "Deploy to target"},
            ],
        },
        "maintenance": {
            "keywords": ["update", "upgrade", "maintenance", "cleanup", "refactor"],
            "steps": [
                {"type": StepType.SHELL_EXEC, "desc": "Check current state"},
                {"type": StepType.SHELL_EXEC, "desc": "Update dependencies"},
                {"type": StepType.CODE_SEARCH, "desc": "Identify outdated patterns"},
                {"type": StepType.FILE_READ, "desc": "Review files to update"},
                {"type": StepType.FILE_WRITE, "desc": "Apply updates"},
                {"type": StepType.SHELL_EXEC, "desc": "Verify changes"},
            ],
        },
        "backup": {
            "keywords": ["backup", "archive", "snapshot", "save copy"],
            "steps": [
                {"type": StepType.DIRECTORY_LIST, "desc": "Identify files to backup"},
                {"type": StepType.SHELL_EXEC, "desc": "Create backup archive"},
                {"type": StepType.CONDITION_CHECK, "desc": "Verify backup integrity"},
            ],
        },
    }

    def __init__(self):
        self._compiled_patterns = {}
        for step_type, patterns in self.PATTERNS.items():
            self._compiled_patterns[step_type] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]

    def decompose(self, task_description: str, task_id: str = "") -> TaskPlan:
        """
        Decompose a natural language task description into an executable plan.

        Args:
            task_description: Natural language description of the task to perform.
            task_id: Optional unique task identifier.

        Returns:
            A TaskPlan containing the decomposed steps.
        """
        import uuid
        from datetime import datetime, timezone

        if not task_id:
            task_id = str(uuid.uuid4())[:8]

        # Try to match complex task templates first
        plan = self._match_template(task_description, task_id)
        if plan:
            return plan

        # Fall back to pattern-based decomposition
        plan = self._pattern_decompose(task_description, task_id)
        return plan

    def _match_template(self, description: str, task_id: str) -> Optional[TaskPlan]:
        """Try to match the description against known task templates."""
        desc_lower = description.lower()

        for template_name, template in self.TASK_TEMPLATES.items():
            for keyword in template["keywords"]:
                if keyword in desc_lower:
                    plan = TaskPlan(
                        task_id=task_id,
                        title=f"{template_name.replace('_', ' ').title()} Task",
                        description=description,
                        tags=[template_name],
                    )
                    for i, step_def in enumerate(template["steps"]):
                        step = TaskStep(
                            step_id=i + 1,
                            step_type=step_def["type"],
                            description=step_def["desc"],
                            command=self._infer_command(description, step_def["type"]),
                        )
                        plan.add_step(step)
                    return plan
        return None

    def _pattern_decompose(self, description: str, task_id: str) -> TaskPlan:
        """Decompose task using regex pattern matching."""
        from datetime import datetime, timezone

        plan = TaskPlan(
            task_id=task_id,
            title=self._extract_title(description),
            description=description,
            created_at=datetime.now(timezone.utc).isoformat(),
        )

        step_id = 0
        matched_types = set()

        # Scan for all matching step types
        for step_type, patterns in self._compiled_patterns.items():
            for pattern in patterns:
                match = pattern.search(description)
                if match:
                    if step_type not in matched_types:
                        matched_types.add(step_type)
                        step_id += 1
                        step = TaskStep(
                            step_id=step_id,
                            step_type=step_type,
                            description=self._generate_step_description(step_type, description),
                            command=self._infer_command(description, step_type),
                            risk_level=self._assess_risk(step_type),
                        )
                        plan.add_step(step)

        # If no patterns matched, create a generic shell execution plan
        if not plan.steps:
            step_id += 1
            plan.add_step(TaskStep(
                step_id=step_id,
                step_type=StepType.SHELL_EXEC,
                description=f"Execute task: {description[:100]}",
                command=description,
                risk_level="medium",
            ))

        return plan

    def _extract_title(self, description: str) -> str:
        """Extract a concise title from the task description."""
        # Take the first sentence or clause
        title = description.split(".")[0].split("\n")[0].strip()
        if len(title) > 80:
            title = title[:77] + "..."
        return title

    def _generate_step_description(self, step_type: StepType, context: str) -> str:
        """Generate a human-readable step description."""
        descriptions = {
            StepType.FILE_READ: f"Read file contents based on: {context[:60]}",
            StepType.FILE_WRITE: f"Write/create file as specified: {context[:60]}",
            StepType.FILE_DELETE: f"Delete file as specified: {context[:60]}",
            StepType.SHELL_EXEC: f"Execute shell command: {context[:60]}",
            StepType.GIT_OPERATION: f"Perform Git operation: {context[:60]}",
            StepType.CODE_SEARCH: f"Search code for pattern: {context[:60]}",
            StepType.HTTP_REQUEST: f"Make HTTP request: {context[:60]}",
            StepType.FILE_SEARCH: f"Search for files matching: {context[:60]}",
            StepType.DIRECTORY_LIST: f"List directory contents: {context[:60]}",
            StepType.CONDITION_CHECK: f"Verify condition: {context[:60]}",
        }
        return descriptions.get(step_type, f"Execute step: {context[:60]}")

    def _infer_command(self, description: str, step_type: StepType) -> str:
        """Infer the actual command to execute based on context."""
        desc_lower = description.lower()

        if step_type == StepType.DIRECTORY_LIST:
            # Extract path from description
            match = re.search(r"(?:in|of|under)\s+[`']?([\w./\-]+)[`']?", description, re.I)
            return match.group(1) if match else "."

        if step_type == StepType.FILE_SEARCH:
            match = re.search(r"(?:named|matching|with)\s+[`']?([^`']+)[`']?", description, re.I)
            return match.group(1) if match else "*"

        if step_type == StepType.SHELL_EXEC:
            # Try to extract a direct command
            match = re.search(r"[`']([^`']+)[`']", description)
            if match:
                return match.group(1)
            # Extract common commands
            for cmd in ["pip install", "npm install", "cargo build", "make build",
                        "python ", "node ", "go run", "docker ", "pytest", "npm test"]:
                if cmd in desc_lower:
                    idx = desc_lower.index(cmd)
                    return description[idx:].strip().rstrip(".")

        if step_type == StepType.GIT_OPERATION:
            match = re.search(r"(git\s+[\w\-]+(?:\s+[\w\-]+)*)", description, re.I)
            return match.group(1) if match else "git status"

        if step_type == StepType.CODE_SEARCH:
            match = re.search(r"[`']([^`']+)[`']", description)
            return match.group(1) if match else ""

        if step_type == StepType.HTTP_REQUEST:
            match = re.search(r"(?:https?://[\w./\-?=&]+)", description, re.I)
            return match.group(1) if match else ""

        return ""

    def _assess_risk(self, step_type: StepType) -> str:
        """Assess the risk level of a step type."""
        risk_map = {
            StepType.FILE_DELETE: "high",
            StepType.FILE_WRITE: "medium",
            StepType.SHELL_EXEC: "medium",
            StepType.GIT_OPERATION: "medium",
            StepType.HTTP_REQUEST: "low",
            StepType.FILE_READ: "low",
            StepType.CODE_SEARCH: "low",
            StepType.FILE_SEARCH: "low",
            StepType.DIRECTORY_LIST: "low",
            StepType.CONDITION_CHECK: "low",
        }
        return risk_map.get(step_type, "low")

    def refine_plan(self, plan: TaskPlan, user_feedback: str) -> TaskPlan:
        """
        Refine an existing plan based on user feedback.

        Args:
            plan: The existing task plan to refine.
            user_feedback: Natural language feedback for modifications.

        Returns:
            An updated TaskPlan.
        """
        feedback_lower = user_feedback.lower()

        # Handle "add step" requests
        if any(kw in feedback_lower for kw in ["add", "insert", "new step", "also"]):
            new_step = self._pattern_decompose(user_feedback, plan.task_id)
            if new_step.steps:
                for step in new_step.steps:
                    step.step_id = len(plan.steps) + 1
                    plan.add_step(step)

        # Handle "remove step" requests
        if any(kw in feedback_lower for kw in ["remove", "delete", "skip", "drop"]):
            match = re.search(r"step\s*(\d+)", feedback_lower)
            if match:
                step_num = int(match.group(1))
                plan.steps = [s for s in plan.steps if s.step_id != step_num]
                # Re-number steps
                for i, step in enumerate(plan.steps):
                    step.step_id = i + 1

        # Handle "change order" requests
        if any(kw in feedback_lower for kw in ["reorder", "swap", "move", "before", "after"]):
            match = re.search(r"step\s*(\d+)\s*(?:before|after)\s*step\s*(\d+)", feedback_lower)
            if match:
                pos_a = int(match.group(1)) - 1
                pos_b = int(match.group(2)) - 1
                if 0 <= pos_a < len(plan.steps) and 0 <= pos_b < len(plan.steps):
                    step = plan.steps.pop(pos_a)
                    target_pos = pos_b if pos_a > pos_b else pos_b - 1
                    plan.steps.insert(target_pos, step)
                    for i, step in enumerate(plan.steps):
                        step.step_id = i + 1

        return plan
