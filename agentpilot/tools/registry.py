"""
Built-in tool registry - Manages available tools for task execution.
内置工具注册表 - 管理可用于任务执行的工具集。
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Optional


class ToolCategory(Enum):
    """Tool category classification."""
    FILE_OPS = "file_operations"
    SHELL = "shell"
    GIT = "git"
    SEARCH = "search"
    NETWORK = "network"
    SYSTEM = "system"
    CUSTOM = "custom"


@dataclass
class ToolInfo:
    """Information about a registered tool."""
    name: str
    description: str
    category: ToolCategory
    risk_level: str = "low"  # low, medium, high
    requires_args: bool = False
    arg_schema: dict = field(default_factory=dict)
    examples: list = field(default_factory=list)
    tags: list = field(default_factory=list)


class ToolRegistry:
    """
    Registry of built-in tools available for task execution.
    """

    def __init__(self):
        self._tools: dict[str, ToolInfo] = {}
        self._register_builtin_tools()

    def _register_builtin_tools(self):
        """Register all built-in tools."""
        tools = [
            ToolInfo(
                name="file_read",
                description="Read contents of a file or directory listing",
                category=ToolCategory.FILE_OPS,
                risk_level="low",
                requires_args=True,
                arg_schema={"path": {"type": "string", "required": True, "description": "File path to read"}},
                examples=["read the file config.json", "show contents of src/main.py"],
                tags=["file", "read", "view", "cat"],
            ),
            ToolInfo(
                name="file_write",
                description="Create or overwrite a file with specified content",
                category=ToolCategory.FILE_OPS,
                risk_level="medium",
                requires_args=True,
                arg_schema={
                    "path": {"type": "string", "required": True, "description": "File path to write"},
                    "content": {"type": "string", "required": False, "description": "Content to write"},
                },
                examples=["create a file hello.py with print('hello')", "write output to result.txt"],
                tags=["file", "write", "create", "save"],
            ),
            ToolInfo(
                name="file_delete",
                description="Delete a file from the filesystem",
                category=ToolCategory.FILE_OPS,
                risk_level="high",
                requires_args=True,
                arg_schema={"path": {"type": "string", "required": True, "description": "File path to delete"}},
                examples=["delete temp.log", "remove the old backup file"],
                tags=["file", "delete", "remove", "rm"],
            ),
            ToolInfo(
                name="shell_exec",
                description="Execute a shell command or script",
                category=ToolCategory.SHELL,
                risk_level="medium",
                requires_args=True,
                arg_schema={"command": {"type": "string", "required": True, "description": "Shell command to execute"}},
                examples=["run 'python main.py'", "execute 'npm install'", "run build script"],
                tags=["shell", "exec", "run", "command", "execute"],
            ),
            ToolInfo(
                name="git_operation",
                description="Perform Git version control operations",
                category=ToolCategory.GIT,
                risk_level="medium",
                requires_args=False,
                arg_schema={"command": {"type": "string", "required": False, "description": "Git subcommand"}},
                examples=["git commit all changes", "push to remote", "check git status"],
                tags=["git", "commit", "push", "pull", "branch", "merge"],
            ),
            ToolInfo(
                name="code_search",
                description="Search for patterns in source code files",
                category=ToolCategory.SEARCH,
                risk_level="low",
                requires_args=True,
                arg_schema={
                    "pattern": {"type": "string", "required": True, "description": "Search pattern"},
                    "directory": {"type": "string", "required": False, "description": "Directory to search in"},
                },
                examples=["search for 'TODO' in src/", "find all imports of os module"],
                tags=["search", "grep", "find", "pattern"],
            ),
            ToolInfo(
                name="file_search",
                description="Find files matching a name pattern",
                category=ToolCategory.SEARCH,
                risk_level="low",
                requires_args=True,
                arg_schema={
                    "pattern": {"type": "string", "required": True, "description": "File name pattern (glob)"},
                    "directory": {"type": "string", "required": False, "description": "Directory to search in"},
                },
                examples=["find all .py files", "search for files named test_*.py"],
                tags=["find", "locate", "glob", "files"],
            ),
            ToolInfo(
                name="directory_list",
                description="List contents of a directory",
                category=ToolCategory.FILE_OPS,
                risk_level="low",
                requires_args=False,
                arg_schema={"path": {"type": "string", "required": False, "description": "Directory path"}},
                examples=["list files in src/", "show directory contents", "ls the project folder"],
                tags=["ls", "dir", "list", "directory", "folder"],
            ),
            ToolInfo(
                name="http_request",
                description="Make an HTTP request to a URL",
                category=ToolCategory.NETWORK,
                risk_level="low",
                requires_args=True,
                arg_schema={
                    "url": {"type": "string", "required": True, "description": "URL to request"},
                    "method": {"type": "string", "required": False, "description": "HTTP method (GET/POST/etc)"},
                },
                examples=["fetch https://api.example.com/data", "download from URL"],
                tags=["http", "fetch", "curl", "request", "api", "download"],
            ),
            ToolInfo(
                name="condition_check",
                description="Verify a condition before proceeding",
                category=ToolCategory.SYSTEM,
                risk_level="low",
                requires_args=True,
                arg_schema={"condition": {"type": "string", "required": True, "description": "Condition to check"}},
                examples=["check if node_modules exists", "verify python3 is installed"],
                tags=["check", "verify", "condition", "test"],
            ),
        ]

        for tool in tools:
            self._tools[tool.name] = tool

    def get_tool(self, name: str) -> Optional[ToolInfo]:
        """Get a tool by name."""
        return self._tools.get(name)

    def list_tools(self, category: ToolCategory = None) -> list:
        """List all registered tools, optionally filtered by category."""
        tools = list(self._tools.values())
        if category:
            tools = [t for t in tools if t.category == category]
        return tools

    def search_tools(self, query: str) -> list:
        """Search tools by keyword, description, or tags."""
        query_lower = query.lower()
        results = []
        for tool in self._tools.values():
            if (query_lower in tool.name.lower() or
                query_lower in tool.description.lower() or
                any(query_lower in tag for tag in tool.tags)):
                results.append(tool)
        return results

    def get_tools_summary(self) -> dict:
        """Get a summary of all tools by category."""
        summary = {}
        for tool in self._tools.values():
            cat = tool.category.value
            if cat not in summary:
                summary[cat] = []
            summary[cat].append({
                "name": tool.name,
                "description": tool.description,
                "risk_level": tool.risk_level,
            })
        return summary
