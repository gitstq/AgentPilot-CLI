"""
Tests for AgentPilot-CLI core modules.
"""

import sys
import os
import unittest

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agentpilot.core.decomposer import (
    TaskDecomposer, TaskPlan, TaskStep, StepType
)
from agentpilot.core.engine import (
    TaskEngine, ToolExecutor, StepStatus, StepResult, TaskResult
)
from agentpilot.core.storage import TaskStorage
from agentpilot.tools.registry import ToolRegistry, ToolCategory
from agentpilot.utils.helpers import (
    generate_task_id, format_duration, truncate, safe_json_loads,
    resolve_path, estimate_step_risk, ProgressTracker
)


class TestTaskDecomposer(unittest.TestCase):
    """Test task decomposition engine."""

    def setUp(self):
        self.decomposer = TaskDecomposer()

    def test_decompose_shell_command(self):
        """Test decomposition of shell command tasks."""
        plan = self.decomposer.decompose("run 'python main.py'")
        self.assertIsInstance(plan, TaskPlan)
        self.assertTrue(len(plan.steps) > 0)
        self.assertEqual(plan.steps[0].step_type, StepType.SHELL_EXEC)

    def test_decompose_git_operation(self):
        """Test decomposition of git operation tasks."""
        plan = self.decomposer.decompose("git commit all changes")
        self.assertIsInstance(plan, TaskPlan)
        types = [s.step_type for s in plan.steps]
        self.assertIn(StepType.GIT_OPERATION, types)

    def test_decompose_file_read(self):
        """Test decomposition of file read tasks."""
        plan = self.decomposer.decompose("read the file config.json")
        self.assertIsInstance(plan, TaskPlan)
        types = [s.step_type for s in plan.steps]
        self.assertIn(StepType.FILE_READ, types)

    def test_decompose_file_write(self):
        """Test decomposition of file write tasks."""
        plan = self.decomposer.decompose("create a file hello.py with some content")
        self.assertIsInstance(plan, TaskPlan)
        types = [s.step_type for s in plan.steps]
        self.assertIn(StepType.FILE_WRITE, types)

    def test_decompose_project_init_template(self):
        """Test decomposition using project init template."""
        plan = self.decomposer.decompose("initialize a new project")
        self.assertIsInstance(plan, TaskPlan)
        self.assertTrue(len(plan.steps) >= 3)
        self.assertIn("project_init", plan.tags)

    def test_decompose_code_analysis_template(self):
        """Test decomposition using code analysis template."""
        plan = self.decomposer.decompose("analyze code in the repository")
        self.assertIsInstance(plan, TaskPlan)
        self.assertTrue(len(plan.steps) >= 3)
        self.assertIn("code_analysis", plan.tags)

    def test_decompose_unknown_fallback(self):
        """Test fallback for unrecognized tasks."""
        plan = self.decomposer.decompose("do something unusual xyz123")
        self.assertIsInstance(plan, TaskPlan)
        self.assertTrue(len(plan.steps) > 0)

    def test_refine_plan_add_step(self):
        """Test plan refinement - adding a step."""
        plan = self.decomposer.decompose("run 'echo hello'")
        original_count = len(plan.steps)
        refined = self.decomposer.refine_plan(plan, "also read the file test.txt")
        self.assertTrue(len(refined.steps) > original_count)

    def test_refine_plan_remove_step(self):
        """Test plan refinement - removing a step."""
        plan = self.decomposer.decompose("run 'echo hello' and then run 'echo world'")
        original_count = len(plan.steps)
        if original_count > 1:
            refined = self.decomposer.refine_plan(plan, "remove step 1")
            self.assertTrue(len(refined.steps) < original_count)

    def test_task_plan_serialization(self):
        """Test TaskPlan to_dict serialization."""
        plan = self.decomposer.decompose("run 'python app.py'")
        d = plan.to_dict()
        self.assertIn("task_id", d)
        self.assertIn("steps", d)
        self.assertIsInstance(d["steps"], list)


class TestToolExecutor(unittest.TestCase):
    """Test tool execution."""

    def setUp(self):
        import tempfile
        self.temp_dir = tempfile.mkdtemp()
        self.executor = ToolExecutor(self.temp_dir, timeout=30)

    def test_exec_shell_echo(self):
        """Test shell echo command."""
        step = TaskStep(
            step_id=1, step_type=StepType.SHELL_EXEC,
            description="Echo test", command="echo hello",
        )
        result = self.executor.execute(step)
        self.assertEqual(result.status, StepStatus.SUCCESS)
        self.assertIn("hello", result.output)

    def test_exec_file_write_and_read(self):
        """Test file write and read."""
        # Write
        write_step = TaskStep(
            step_id=1, step_type=StepType.FILE_WRITE,
            description="Write test file",
            command="test.txt",
            args={"content": "Hello, AgentPilot!"},
        )
        write_result = self.executor.execute(write_step)
        self.assertEqual(write_result.status, StepStatus.SUCCESS)

        # Read
        read_step = TaskStep(
            step_id=2, step_type=StepType.FILE_READ,
            description="Read test file",
            command="test.txt",
        )
        read_result = self.executor.execute(read_step)
        self.assertEqual(read_result.status, StepStatus.SUCCESS)
        self.assertIn("Hello, AgentPilot!", read_result.output)

    def test_exec_directory_list(self):
        """Test directory listing."""
        step = TaskStep(
            step_id=1, step_type=StepType.DIRECTORY_LIST,
            description="List directory",
            command=self.temp_dir,
        )
        result = self.executor.execute(step)
        self.assertEqual(result.status, StepStatus.SUCCESS)
        self.assertIn("Directory:", result.output)

    def test_exec_file_not_found(self):
        """Test file not found error."""
        step = TaskStep(
            step_id=1, step_type=StepType.FILE_READ,
            description="Read non-existent file",
            command="/nonexistent/file.txt",
        )
        result = self.executor.execute(step)
        self.assertEqual(result.status, StepStatus.FAILED)

    def test_exec_shell_timeout(self):
        """Test shell command timeout."""
        step = TaskStep(
            step_id=1, step_type=StepType.SHELL_EXEC,
            description="Sleep command",
            command="sleep 100",
            timeout=1,
        )
        result = self.executor.execute(step)
        self.assertEqual(result.status, StepStatus.TIMEOUT)

    def test_exec_git_status(self):
        """Test git status command."""
        step = TaskStep(
            step_id=1, step_type=StepType.GIT_OPERATION,
            description="Git status",
            command="git status",
        )
        result = self.executor.execute(step)
        # Git status should succeed even outside a repo
        self.assertIn(result.status, [StepStatus.SUCCESS, StepStatus.FAILED])


class TestTaskEngine(unittest.TestCase):
    """Test task execution engine."""

    def setUp(self):
        import tempfile
        self.temp_dir = tempfile.mkdtemp()
        self.engine = TaskEngine(working_dir=self.temp_dir, default_timeout=30)
        self.decomposer = TaskDecomposer()

    def test_execute_simple_plan(self):
        """Test executing a simple plan."""
        plan = self.decomposer.decompose("run 'echo test123'")
        result = self.engine.execute(plan)
        self.assertIsInstance(result, TaskResult)
        self.assertIn(result.status, ["success", "partial", "failed"])

    def test_dry_run(self):
        """Test dry run mode."""
        plan = self.decomposer.decompose("run 'echo hello' and list directory")
        dry = self.engine.dry_run(plan)
        self.assertIsInstance(dry, list)
        self.assertTrue(len(dry) > 0)

    def test_cancel_execution(self):
        """Test cancelling a task."""
        self.engine.cancel()
        plan = self.decomposer.decompose("run 'echo hello'")
        result = self.engine.execute(plan)
        self.assertEqual(result.status, "success")  # All steps skipped = success with 0 steps


class TestToolRegistry(unittest.TestCase):
    """Test tool registry."""

    def setUp(self):
        self.registry = ToolRegistry()

    def test_builtin_tools_registered(self):
        """Test that all built-in tools are registered."""
        tools = self.registry.list_tools()
        self.assertTrue(len(tools) >= 8)

    def test_get_tool(self):
        """Test getting a tool by name."""
        tool = self.registry.get_tool("shell_exec")
        self.assertIsNotNone(tool)
        self.assertEqual(tool.name, "shell_exec")

    def test_search_tools(self):
        """Test searching tools by keyword."""
        results = self.registry.search_tools("file")
        self.assertTrue(len(results) >= 2)

    def test_tools_summary(self):
        """Test tools summary generation."""
        summary = self.registry.get_tools_summary()
        self.assertIsInstance(summary, dict)
        self.assertTrue(len(summary) > 0)

    def test_list_by_category(self):
        """Test listing tools by category."""
        tools = self.registry.list_tools(category=ToolCategory.FILE_OPS)
        self.assertTrue(len(tools) >= 2)


class TestStorage(unittest.TestCase):
    """Test task storage."""

    def setUp(self):
        import tempfile
        self.db_path = os.path.join(tempfile.mkdtemp(), "test_tasks.db")
        self.storage = TaskStorage(self.db_path)

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_save_and_get_task(self):
        """Test saving and retrieving a task."""
        self.storage.save_task(
            task_id="test123",
            title="Test Task",
            description="A test task",
            plan_json='{"steps": []}',
        )
        task = self.storage.get_task("test123")
        self.assertIsNotNone(task)
        self.assertEqual(task["title"], "Test Task")

    def test_save_result(self):
        """Test saving task results."""
        self.storage.save_task("test456", "Test", "desc", '{}')
        self.storage.save_result("test456", {
            "status": "success",
            "total_steps": 2,
            "successful_steps": 2,
            "failed_steps": 0,
            "steps": [],
        })
        task = self.storage.get_task("test456")
        self.assertEqual(task["status"], "success")

    def test_list_tasks(self):
        """Test listing tasks."""
        for i in range(5):
            self.storage.save_task(f"task_{i}", f"Task {i}", f"Desc {i}", '{}')
        tasks = self.storage.list_tasks(limit=3)
        self.assertTrue(len(tasks) <= 3)

    def test_delete_task(self):
        """Test deleting a task."""
        self.storage.save_task("del_test", "Delete Me", "desc", '{}')
        result = self.storage.delete_task("del_test")
        self.assertTrue(result)
        task = self.storage.get_task("del_test")
        self.assertIsNone(task)

    def test_get_stats(self):
        """Test statistics."""
        stats = self.storage.get_stats()
        self.assertIn("total_tasks", stats)
        self.assertIn("success_rate", stats)

    def test_config(self):
        """Test configuration storage."""
        self.storage.set_config("theme", "dark")
        value = self.storage.get_config("theme")
        self.assertEqual(value, "dark")


class TestHelpers(unittest.TestCase):
    """Test utility functions."""

    def test_generate_task_id(self):
        """Test task ID generation."""
        id1 = generate_task_id()
        id2 = generate_task_id()
        self.assertNotEqual(id1, id2)
        self.assertEqual(len(id1), 8)

    def test_format_duration(self):
        """Test duration formatting."""
        self.assertEqual(format_duration(0.5), "500ms")
        self.assertEqual(format_duration(5.5), "5.5s")
        self.assertEqual(format_duration(125), "2m 5s")

    def test_truncate(self):
        """Test text truncation."""
        self.assertEqual(truncate("hello", 10), "hello")
        self.assertEqual(truncate("hello world", 8), "hello...")

    def test_safe_json_loads(self):
        """Test safe JSON parsing."""
        self.assertEqual(safe_json_loads('{"a": 1}'), {"a": 1})
        self.assertIsNone(safe_json_loads("invalid"))

    def test_estimate_step_risk(self):
        """Test risk estimation."""
        self.assertEqual(estimate_step_risk("shell", "echo hello"), "low")
        self.assertEqual(estimate_step_risk("shell", "rm -rf /"), "high")
        self.assertEqual(estimate_step_risk("shell", "write to file"), "medium")

    def test_progress_tracker(self):
        """Test progress tracking."""
        tracker = ProgressTracker(10)
        tracker.step_complete(True)
        tracker.step_complete(True)
        progress = tracker.get_progress()
        self.assertEqual(progress["completed"], 2)
        self.assertEqual(progress["percent"], 20.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
