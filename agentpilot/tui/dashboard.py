"""
Terminal UI dashboard using Rich library.
终端UI仪表盘 - 基于Rich库的交互式终端界面。
"""

import sys
from typing import Optional

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
    from rich.text import Text
    from rich.tree import Tree
    from rich.layout import Layout
    from rich.live import Live
    from rich.prompt import Prompt, Confirm
    from rich.columns import Columns
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


class Dashboard:
    """
    Rich-based terminal UI dashboard for AgentPilot.
    Falls back to plain text output if Rich is not installed.
    """

    # Color scheme
    COLORS = {
        "primary": "cyan",
        "success": "green",
        "warning": "yellow",
        "error": "red",
        "info": "blue",
        "muted": "dim",
        "highlight": "bold bright_white",
        "step_running": "cyan",
        "step_success": "green",
        "step_failed": "red",
        "step_pending": "dim",
        "step_timeout": "yellow",
        "risk_low": "green",
        "risk_medium": "yellow",
        "risk_high": "red",
    }

    def __init__(self):
        if RICH_AVAILABLE:
            self.console = Console()
        else:
            self.console = None

    def print_banner(self):
        """Print the AgentPilot welcome banner."""
        if self.console:
            banner = Text()
            banner.append("\n  🚀 ", style="bold")
            banner.append("AgentPilot-CLI", style="bold bright_cyan")
            banner.append("  v1.0.0\n", style="dim")
            banner.append("  🦞 Lightweight Terminal AI Agent Task Orchestration Engine\n", style="cyan")
            banner.append("  ─────────────────────────────────────────────\n", style="dim")
            self.console.print(banner)
        else:
            print("\n  🚀 AgentPilot-CLI v1.0.0")
            print("  🦞 Lightweight Terminal AI Agent Task Orchestration Engine")
            print("  " + "─" * 50)

    def print_task_plan(self, plan_dict: dict):
        """Display a task execution plan."""
        if self.console:
            # Title panel
            title = f"📋 Task Plan: {plan_dict.get('title', 'Untitled')}"
            self.console.print(Panel(title, style="cyan", box=box.DOUBLE))

            # Steps table
            table = Table(
                title="Execution Steps",
                box=box.ROUNDED,
                show_lines=True,
                title_style="bold cyan",
            )
            table.add_column("#", style="bold", width=4, justify="center")
            table.add_column("Type", style="cyan", width=16)
            table.add_column("Description", style="white", min_width=30)
            table.add_column("Command", style="dim", max_width=40)
            table.add_column("Risk", width=6, justify="center")
            table.add_column("Timeout", style="dim", width=8, justify="center")

            for step in plan_dict.get("steps", []):
                risk_color = self.COLORS.get(f"risk_{step.get('risk_level', 'low')}", "white")
                table.add_row(
                    str(step["step_id"]),
                    step.get("step_type", "?"),
                    step.get("description", ""),
                    step.get("command", "")[:40] or "(auto)",
                    f"[{risk_color}]{step.get('risk_level', 'low').upper()}[/{risk_color}]",
                    f"{step.get('timeout', 300)}s",
                )

            self.console.print(table)
        else:
            print(f"\n📋 Task Plan: {plan_dict.get('title', 'Untitled')}")
            print("─" * 60)
            for step in plan_dict.get("steps", []):
                print(f"  Step {step['step_id']}: [{step.get('step_type', '?')}] "
                      f"{step.get('description', '')}")
                print(f"    Command: {step.get('command', '(auto)')}")
                print(f"    Risk: {step.get('risk_level', 'low')} | "
                      f"Timeout: {step.get('timeout', 300)}s")

    def print_step_progress(self, step_id: int, total: int, description: str):
        """Print step execution progress."""
        if self.console:
            self.console.print(
                f"  ⏳ [{step_id}/{total}] {description}",
                style="cyan",
            )
        else:
            print(f"  ⏳ [{step_id}/{total}] {description}")

    def print_step_result(self, step_result: dict):
        """Print the result of a single step."""
        status = step_result.get("status", "unknown")
        step_id = step_result.get("step_id", "?")
        duration = step_result.get("duration", 0)

        status_icons = {
            "success": ("✅", "green"),
            "failed": ("❌", "red"),
            "timeout": ("⏰", "yellow"),
            "skipped": ("⏭️", "dim"),
            "running": ("🔄", "cyan"),
        }

        icon, color = status_icons.get(status, ("❓", "white"))

        if self.console:
            self.console.print(
                f"  {icon} Step {step_id}: {status.upper()} "
                f"[dim]({duration:.2f}s)[/dim]",
                style=color,
            )
            if step_result.get("error"):
                self.console.print(
                    f"     [red]Error: {step_result['error'][:200]}[/red]"
                )
            if step_result.get("output"):
                output = step_result["output"][:300]
                self.console.print(
                    f"     [dim]{output}[/dim]"
                )
        else:
            print(f"  {icon} Step {step_id}: {status.upper()} ({duration:.2f}s)")
            if step_result.get("error"):
                print(f"     Error: {step_result['error'][:200]}")

    def print_task_result(self, result_dict: dict):
        """Print the final task execution result."""
        status = result_dict.get("status", "unknown")
        total = result_dict.get("total_steps", 0)
        success = result_dict.get("successful_steps", 0)
        failed = result_dict.get("failed_steps", 0)
        duration = result_dict.get("total_duration", 0)

        status_config = {
            "success": ("✅ ALL STEPS COMPLETED", "green"),
            "partial": ("⚠️ PARTIAL SUCCESS", "yellow"),
            "failed": ("❌ EXECUTION FAILED", "red"),
        }
        icon_text, color = status_config.get(status, ("❓ UNKNOWN", "white"))

        if self.console:
            self.console.print()
            self.console.print(
                Panel(
                    f"{icon_text}\n\n"
                    f"  Total Steps: {total}\n"
                    f"  Successful: [green]{success}[/green]\n"
                    f"  Failed: [red]{failed}[/red]\n"
                    f"  Duration: {duration:.2f}s\n\n"
                    f"  {result_dict.get('summary', '')}",
                    title="📊 Task Result",
                    style=color,
                    box=box.DOUBLE,
                )
            )
        else:
            print(f"\n📊 Task Result: {icon_text}")
            print(f"  Total: {total} | Success: {success} | Failed: {failed} | Duration: {duration:.2f}s")
            print(f"  {result_dict.get('summary', '')}")

    def print_task_history(self, tasks: list):
        """Display task execution history."""
        if not tasks:
            if self.console:
                self.console.print("  [dim]No tasks found.[/dim]")
            else:
                print("  No tasks found.")
            return

        if self.console:
            table = Table(
                title="📜 Task History",
                box=box.ROUNDED,
                title_style="bold cyan",
            )
            table.add_column("ID", style="cyan", width=10)
            table.add_column("Title", style="white", min_width=25)
            table.add_column("Status", width=10, justify="center")
            table.add_column("Steps", width=8, justify="center")
            table.add_column("Duration", width=10, justify="right")
            table.add_column("Created", style="dim", width=20)

            for task in tasks:
                status = task.get("status", "?")
                status_color = {
                    "success": "green", "partial": "yellow",
                    "failed": "red", "pending": "dim",
                }.get(status, "white")

                result = {}
                if task.get("result_json"):
                    import json
                    try:
                        result = json.loads(task["result_json"])
                    except (json.JSONDecodeError, TypeError):
                        pass

                table.add_row(
                    task.get("id", "?"),
                    (task.get("title", "")[:35] + "...") if len(task.get("title", "")) > 35 else task.get("title", ""),
                    f"[{status_color}]{status.upper()}[/{status_color}]",
                    str(result.get("total_steps", "?")),
                    f"{result.get('total_duration', 0):.1f}s",
                    task.get("created_at", "")[:19],
                )

            self.console.print(table)
        else:
            print("\n📜 Task History:")
            for task in tasks:
                print(f"  [{task.get('id', '?')}] {task.get('title', '?')} "
                      f"- {task.get('status', '?')}")

    def print_stats(self, stats: dict):
        """Display task execution statistics."""
        if self.console:
            self.console.print()
            self.console.print(
                Panel(
                    f"  📊 Total Tasks: [bold]{stats['total_tasks']}[/bold]\n"
                    f"  ✅ Successful: [green]{stats['successful']}[/green]\n"
                    f"  ❌ Failed: [red]{stats['failed']}[/red]\n"
                    f"  ⚠️ Partial: [yellow]{stats['partial']}[/yellow]\n"
                    f"  ⏳ Pending: [dim]{stats['pending']}[/dim]\n"
                    f"  📈 Success Rate: [bold cyan]{stats['success_rate']}%[/bold cyan]\n"
                    f"  ⏱️ Avg Duration: [bold]{stats['avg_duration']}s[/bold]",
                    title="📈 Execution Statistics",
                    style="cyan",
                    box=box.ROUNDED,
                )
            )
        else:
            print(f"\n📈 Statistics:")
            print(f"  Total: {stats['total_tasks']} | Success: {stats['successful']} | "
                  f"Failed: {stats['failed']} | Rate: {stats['success_rate']}%")

    def print_tools_list(self, tools_summary: dict):
        """Display available tools."""
        if self.console:
            tree = Tree("🛠️ [bold]Available Tools[/bold]")
            for category, tools in tools_summary.items():
                branch = tree.add(f"📁 [cyan]{category}[/cyan]")
                for tool in tools:
                    risk_color = self.COLORS.get(f"risk_{tool['risk_level']}", "white")
                    branch.add(
                        f"  🔧 [white]{tool['name']}[/white] - "
                        f"{tool['description']} "
                        f"[{risk_color}]{tool['risk_level']}[/{risk_color}]"
                    )
            self.console.print(tree)
        else:
            print("\n🛠️ Available Tools:")
            for category, tools in tools_summary.items():
                print(f"  📁 {category}:")
                for tool in tools:
                    print(f"    🔧 {tool['name']} - {tool['description']}")

    def confirm(self, message: str, default: bool = True) -> bool:
        """Ask for user confirmation."""
        if self.console:
            return Confirm.ask(f"  {message}", default=default)
        return default

    def prompt(self, message: str, default: str = "") -> str:
        """Prompt for user input."""
        if self.console:
            return Prompt.ask(f"  {message}", default=default)
        return input(f"  {message} [{default}]: ") or default

    def print_info(self, message: str):
        """Print an informational message."""
        if self.console:
            self.console.print(f"  ℹ️ [cyan]{message}[/cyan]")
        else:
            print(f"  ℹ️ {message}")

    def print_success(self, message: str):
        """Print a success message."""
        if self.console:
            self.console.print(f"  ✅ [green]{message}[/green]")
        else:
            print(f"  ✅ {message}")

    def print_warning(self, message: str):
        """Print a warning message."""
        if self.console:
            self.console.print(f"  ⚠️ [yellow]{message}[/yellow]")
        else:
            print(f"  ⚠️ {message}")

    def print_error(self, message: str):
        """Print an error message."""
        if self.console:
            self.console.print(f"  ❌ [red]{message}[/red]")
        else:
            print(f"  ❌ {message}")

    def print_help(self):
        """Print help information."""
        if self.console:
            help_text = """
[bold cyan]🚀 AgentPilot-CLI — Usage Guide[/bold cyan]

[bold]Commands:[/bold]
  [cyan]run <task>[/cyan]       Execute a task from natural language description
  [cyan]plan <task>[/cyan]      Show execution plan without running (dry run)
  [cyan]history[/cyan]          Show task execution history
  [cyan]stats[/cyan]            Show execution statistics
  [cyan]tools[/cyan]            List available tools
  [cyan]info <task_id>[/cyan]   Show details of a specific task
  [cyan]clear[/cyan]            Clear task history
  [cyan]help[/cyan]             Show this help message
  [cyan]quit[/cyan]             Exit AgentPilot

[bold]Examples:[/bold]
  [dim]run "analyze the project structure and find all Python files"[/dim]
  [dim]run "create a new Python project with tests"[/dim]
  [dim]run "git commit all changes with message 'fix: update config'"[/dim]
  [dim]plan "search for TODO comments in src/"[/dim]
  [dim]run "list all files in the current directory"[/dim]

[bold]Options:[/bold]
  [cyan]--no-confirm[/cyan]      Skip confirmation before execution
  [cyan]--timeout N[/cyan]      Set default timeout in seconds (default: 300)
  [cyan]--dir PATH[/cyan]        Set working directory
  [cyan]--retries N[/cyan]       Set max retry count (default: 2)
"""
            self.console.print(Panel(help_text, title="📖 Help", border_style="cyan", box=box.ROUNDED))
        else:
            print(__doc__)
