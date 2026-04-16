from __future__ import annotations

import enum
import logging
from dataclasses import dataclass, field
from typing import Any, Callable

logger = logging.getLogger(__name__)


class AgentMode(enum.Enum):
    READ_ONLY = "read-only"
    WORKSPACE_WRITE = "workspace-write"
    FULL_ACCESS = "full-access"


@dataclass
class Task:
    description: str
    context: dict[str, Any] = field(default_factory=dict)


@dataclass
class Plan:
    steps: list[str] = field(default_factory=list)
    current_step: int = 0


@dataclass
class ExecutionResult:
    success: bool
    output: Any = None
    error: str | None = None


@dataclass
class StepResult:
    step_index: int
    execution: ExecutionResult
    verification_passed: bool = False
    verification_error: str | None = None


@dataclass
class AgentReport:
    task_description: str
    iterations: int
    mode: AgentMode
    steps_results: list[StepResult]
    successful: bool
    final_output: Any = None
    error_summary: str | None = None


class AgentOrchestrator:
    MAX_ITERATIONS = 12

    def __init__(
        self,
        mode: AgentMode = AgentMode.WORKSPACE_WRITE,
        executor: Callable[[str, dict[str, Any]], ExecutionResult] | None = None,
        verifier: Callable[[str, str], bool] | None = None,
    ):
        self.mode = mode
        self.executor = executor or self._default_executor
        self.verifier = verifier or self._default_verifier
        self._results: list[StepResult] = []

    def _default_executor(self, action: str, context: dict[str, Any]) -> ExecutionResult:
        return ExecutionResult(success=True, output={"executed": action})

    def _default_verifier(self, action: str, output: str) -> bool:
        return True

    def _plan(self, task: Task) -> Plan:
        steps = [
            "Analyze task requirements",
            "Gather necessary context",
            "Break down into actionable steps",
            "Validate constraints",
            "Generate execution plan",
        ]
        return Plan(steps=steps)

    def _execute(self, step: str, context: dict[str, Any]) -> ExecutionResult:
        match self.mode:
            case AgentMode.READ_ONLY:
                if "write" in step.lower() or "create" in step.lower() or "delete" in step.lower():
                    return ExecutionResult(
                        success=False,
                        error="Operation not permitted in read-only mode",
                    )
            case AgentMode.WORKSPACE_WRITE:
                if "delete" in step.lower() or "remove" in step.lower():
                    return ExecutionResult(
                        success=False,
                        error="Delete operations not permitted in workspace-write mode",
                    )

        try:
            return self.executor(step, context)
        except Exception as e:
            logger.exception("Execution failed")
            return ExecutionResult(success=False, error=str(e))

    def _verify(self, step: str, result: ExecutionResult) -> tuple[bool, str | None]:
        if not result.success:
            return True, None

        try:
            output_str = str(result.output) if result.output else ""
            passed = self.verifier(step, output_str)
            return passed, None
        except Exception as e:
            logger.exception("Verification failed")
            return False, str(e)

    def execute_task(self, task: Task) -> AgentReport:
        plan = self._plan(task)
        context = task.context.copy()
        context["task"] = task.description

        for iteration in range(self.MAX_ITERATIONS):
            step_index = iteration
            step_description = plan.steps[step_index % len(plan.steps)]

            execution_result = self._execute(step_description, context)
            verification_passed, verification_error = self._verify(
                step_description, execution_result
            )

            step_result = StepResult(
                step_index=step_index,
                execution=execution_result,
                verification_passed=verification_passed,
                verification_error=verification_error,
            )
            self._results.append(step_result)

            if execution_result.success and verification_passed:
                break

        successful = all(
            r.execution.success and r.verification_passed for r in self._results
        )

        error_summary = None
        if errors := [r.execution.error for r in self._results if r.execution.error]:
            error_summary = "; ".join(set(errors))

        return AgentReport(
            task_description=task.description,
            iterations=len(self._results),
            mode=self.mode,
            steps_results=self._results,
            successful=successful,
            final_output=self._results[-1].execution.output if self._results else None,
            error_summary=error_summary,
        )

    def generate_report(self, task: Task) -> AgentReport:
        return self.execute_task(task)