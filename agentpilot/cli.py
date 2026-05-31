#!/usr/bin/env python3
"""
AgentPilot-CLI - Main CLI entry point.
AgentPilot-CLI - 主命令行入口。
"""

import sys
import os
import argparse
import json

# Add parent directory to path for development
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentpilot import __version__
from agentpilot.core.decomposer import TaskDecomposer, TaskPlan
from agentpilot.core.engine import TaskEngine
from agentpilot.core.storage import TaskStorage
from agentpilot.tools.registry import ToolRegistry
from agentpilot.tui.dashboard import Dashboard
from agentpilot.utils.helpers import generate_task_id, format_duration


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="agentpilot",
        description="🚀 AgentPilot-CLI - Lightweight Terminal AI Agent Task Orchestration Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  agentpilot run "analyze the project structure"
  agentpilot run "create a new Python project with tests"
  agentpilot plan "search for TODO comments in src/"
  agentpilot history
  agentpilot stats
  agentpilot tools
        """,
    )

    parser.add_argument("-v", "--version", action="version", version=f"AgentPilot-CLI v{__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Run command
    run_parser = subparsers.add_parser("run", help="Execute a task from natural language description")
    run_parser.add_argument("task", nargs="?", help="Task description in natural language")
    run_parser.add_argument("--no-confirm", action="store_true", help="Skip confirmation before execution")
    run_parser.add_argument("--timeout", type=int, default=300, help="Default timeout in seconds")
    run_parser.add_argument("--dir", type=str, default=".", help="Working directory")
    run_parser.add_argument("--retries", type=int, default=2, help="Max retry count per step")

    # Plan command
    plan_parser = subparsers.add_parser("plan", help="Show execution plan without running (dry run)")
    plan_parser.add_argument("task", nargs="?", help="Task description in natural language")
    plan_parser.add_argument("--dir", type=str, default=".", help="Working directory")

    # History command
    history_parser = subparsers.add_parser("history", help="Show task execution history")
    history_parser.add_argument("--limit", type=int, default=20, help="Number of tasks to show")
    history_parser.add_argument("--status", type=str, help="Filter by status (success/failed/partial/pending)")

    # Stats command
    subparsers.add_parser("stats", help="Show execution statistics")

    # Tools command
    subparsers.add_parser("tools", help="List available tools")

    # Info command
    info_parser = subparsers.add_parser("info", help="Show details of a specific task")
    info_parser.add_argument("task_id", help="Task ID to inspect")

    # Clear command
    clear_parser = subparsers.add_parser("clear", help="Clear task history")
    clear_parser.add_argument("--all", action="store_true", help="Clear all tasks (including successful)")

    # Interactive mode
    subparsers.add_parser("interactive", help="Start interactive mode (default)")

    return parser


def cmd_run(args, dashboard: Dashboard, storage: TaskStorage, decomposer: TaskDecomposer):
    """Execute a task."""
    task_desc = args.task
    if not task_desc:
        task_desc = dashboard.prompt("📝 Describe your task")

    if not task_desc or not task_desc.strip():
        dashboard.print_error("No task description provided.")
        return

    task_id = generate_task_id()

    # Decompose task
    dashboard.print_info(f"Decomposing task: {task_desc[:80]}...")
    plan = decomposer.decompose(task_desc, task_id)

    # Save plan
    storage.save_task(
        task_id=task_id,
        title=plan.title,
        description=plan.description,
        plan_json=json.dumps(plan.to_dict()),
        tags=plan.tags,
    )

    # Display plan
    dashboard.print_task_plan(plan.to_dict())

    # Confirm execution
    if not args.no_confirm:
        if not dashboard.confirm("Execute this plan?", default=True):
            dashboard.print_info("Task cancelled by user.")
            return

    # Create engine
    engine = TaskEngine(
        working_dir=args.dir,
        default_timeout=args.timeout,
        max_retries=args.retries,
        on_step_start=lambda step: dashboard.print_step_progress(
            step.step_id, len(plan.steps), step.description
        ),
        on_step_complete=lambda step, result: dashboard.print_step_result(result.to_dict()),
        on_step_error=lambda step, result: dashboard.print_step_result(result.to_dict()),
    )

    # Execute
    dashboard.print_info("Executing task...")
    result = engine.execute(plan)

    # Save result
    storage.save_result(task_id, result.to_dict())

    # Display result
    dashboard.print_task_result(result.to_dict())


def cmd_plan(args, dashboard: Dashboard, decomposer: TaskDecomposer):
    """Show execution plan without running."""
    task_desc = args.task
    if not task_desc:
        task_desc = dashboard.prompt("📝 Describe your task for planning")

    if not task_desc or not task_desc.strip():
        dashboard.print_error("No task description provided.")
        return

    plan = decomposer.decompose(task_desc)
    dashboard.print_task_plan(plan.to_dict())

    # Show dry run details
    engine = TaskEngine(working_dir=args.dir)
    dry_run = engine.dry_run(plan)
    dashboard.print_info(f"Dry run: {len(dry_run)} steps would be executed")


def cmd_history(args, dashboard: Dashboard, storage: TaskStorage):
    """Show task history."""
    tasks = storage.list_tasks(status=args.status, limit=args.limit)
    dashboard.print_task_history(tasks)


def cmd_stats(args, dashboard: Dashboard, storage: TaskStorage):
    """Show execution statistics."""
    stats = storage.get_stats()
    dashboard.print_stats(stats)


def cmd_tools(args, dashboard: Dashboard, registry: ToolRegistry):
    """List available tools."""
    tools_summary = registry.get_tools_summary()
    dashboard.print_tools_list(tools_summary)


def cmd_info(args, dashboard: Dashboard, storage: TaskStorage):
    """Show task details."""
    task = storage.get_task(args.task_id)
    if not task:
        dashboard.print_error(f"Task '{args.task_id}' not found.")
        return

    plan = {}
    if task.get("plan_json"):
        plan = json.loads(task["plan_json"])

    result = {}
    if task.get("result_json"):
        result = json.loads(task["result_json"])

    dashboard.print_task_plan(plan)
    if result:
        dashboard.print_task_result(result)

    # Show step details
    steps = storage.get_task_steps(args.task_id)
    if steps:
        dashboard.print_info(f"Step details: {len(steps)} steps recorded")


def cmd_clear(args, dashboard: Dashboard, storage: TaskStorage):
    """Clear task history."""
    if args.all:
        if dashboard.confirm("Clear ALL task history?"):
            # Get all tasks and delete them
            tasks = storage.list_tasks(limit=10000)
            count = 0
            for task in tasks:
                storage.delete_task(task["id"])
                count += 1
            dashboard.print_success(f"Cleared {count} tasks.")
    else:
        # Only clear failed/pending tasks
        tasks = storage.list_tasks(limit=10000)
        count = 0
        for task in tasks:
            if task.get("status") in ("failed", "pending"):
                storage.delete_task(task["id"])
                count += 1
        dashboard.print_success(f"Cleared {count} failed/pending tasks.")


def interactive_mode(dashboard: Dashboard, storage: TaskStorage,
                     decomposer: TaskDecomposer, registry: ToolRegistry):
    """Run in interactive mode."""
    dashboard.print_banner()
    dashboard.print_help()

    while True:
        try:
            user_input = dashboard.prompt("\n🦞 agentpilot", default="").strip()

            if not user_input:
                continue

            cmd_parts = user_input.split(maxsplit=1)
            cmd = cmd_parts[0].lower()
            arg = cmd_parts[1] if len(cmd_parts) > 1 else ""

            if cmd in ("quit", "exit", "q"):
                dashboard.print_info("Goodbye! 👋")
                break
            elif cmd == "help":
                dashboard.print_help()
            elif cmd == "run":
                if arg:
                    class Args:
                        pass
                    a = Args()
                    a.task = arg.strip('"\'')
                    a.no_confirm = False
                    a.timeout = 300
                    a.dir = "."
                    a.retries = 2
                    cmd_run(a, dashboard, storage, decomposer)
                else:
                    dashboard.print_error("Usage: run \"<task description>\"")
            elif cmd == "plan":
                if arg:
                    class Args:
                        pass
                    a = Args()
                    a.task = arg.strip('"\'')
                    a.dir = "."
                    cmd_plan(a, dashboard, decomposer)
                else:
                    dashboard.print_error("Usage: plan \"<task description>\"")
            elif cmd == "history":
                class Args:
                    pass
                a = Args()
                a.limit = 20
                a.status = None
                cmd_history(a, dashboard, storage)
            elif cmd == "stats":
                cmd_stats(None, dashboard, storage)
            elif cmd == "tools":
                cmd_tools(None, dashboard, registry)
            elif cmd == "info":
                if arg:
                    class Args:
                        pass
                    a = Args()
                    a.task_id = arg.strip()
                    cmd_info(a, dashboard, storage)
                else:
                    dashboard.print_error("Usage: info <task_id>")
            elif cmd == "clear":
                class Args:
                    pass
                a = Args()
                a.all = "--all" in arg
                cmd_clear(a, dashboard, storage)
            elif cmd == "banner":
                dashboard.print_banner()
            else:
                # Treat as a direct task execution
                class Args:
                    pass
                a = Args()
                a.task = user_input
                a.no_confirm = False
                a.timeout = 300
                a.dir = "."
                a.retries = 2
                cmd_run(a, dashboard, storage, decomposer)

        except KeyboardInterrupt:
            dashboard.print_info("\nUse 'quit' to exit, or Ctrl+C again to force quit.")
            try:
                input()
            except KeyboardInterrupt:
                break
        except Exception as e:
            dashboard.print_error(f"Error: {e}")


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    # Initialize components
    dashboard = Dashboard()
    storage = TaskStorage()
    decomposer = TaskDecomposer()
    registry = ToolRegistry()

    if args.command == "run":
        cmd_run(args, dashboard, storage, decomposer)
    elif args.command == "plan":
        cmd_plan(args, dashboard, decomposer)
    elif args.command == "history":
        cmd_history(args, dashboard, storage)
    elif args.command == "stats":
        cmd_stats(args, dashboard, storage)
    elif args.command == "tools":
        cmd_tools(args, dashboard, registry)
    elif args.command == "info":
        cmd_info(args, dashboard, storage)
    elif args.command == "clear":
        cmd_clear(args, dashboard, storage)
    elif args.command == "interactive":
        interactive_mode(dashboard, storage, decomposer, registry)
    else:
        # Default to interactive mode
        interactive_mode(dashboard, storage, decomposer, registry)


if __name__ == "__main__":
    main()
