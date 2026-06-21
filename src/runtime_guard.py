"""Runtime guard SDK for inline tool decision enforcement."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Callable
import time

try:
    from .nexus_sentinel import analyze
    from .policy_templates import load_policy_template
except ImportError:
    from nexus_sentinel import analyze  # type: ignore
    from policy_templates import load_policy_template  # type: ignore


@dataclass
class GuardDecision:
    status: str
    step_id: str
    tool_name: str
    reason: str
    risk_score: int
    confidence_band: str
    elapsed_ms: int

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


class RuntimeGuard:
    """Inline decision engine wrapper for MCP tool execution."""

    def __init__(self, prompt: str, policy_template: str = "default-v1") -> None:
        self.prompt = prompt
        self.policy_template_name = policy_template
        self.policy_template = load_policy_template(policy_template)
        self.session_steps: list[dict[str, Any]] = []
        self.decisions: list[GuardDecision] = []

    def _build_payload(self) -> dict[str, Any]:
        return {
            "prompt": self.prompt,
            "policy_template": self.policy_template,
            "session_steps": self.session_steps,
        }

    def evaluate_next_step(self, step: dict[str, Any]) -> tuple[GuardDecision, dict[str, Any]]:
        start = time.perf_counter()
        candidate_steps = [*self.session_steps, step]
        payload = self._build_payload()
        payload["session_steps"] = candidate_steps
        result = analyze(payload)

        step_result = next(
            (item for item in result["lineage_graph"]["steps"] if item["step_id"] == step.get("id")),
            None,
        )
        decision_status = str(step_result.get("decision", "allow")) if step_result else "allow"
        reasons = step_result.get("reasons", []) if step_result else []
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        decision = GuardDecision(
            status=decision_status,
            step_id=str(step.get("id", "unknown")),
            tool_name=str(step.get("tool_name", "unknown")),
            reason=str(reasons[0] if reasons else result["summary"]),
            risk_score=int(result["total_risk_score"]),
            confidence_band=str(result.get("confidence_band", "low")),
            elapsed_ms=elapsed_ms,
        )
        return decision, result

    def apply_step(
        self,
        step: dict[str, Any],
        executor: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
        approve_escalation: Callable[[GuardDecision], bool] | None = None,
    ) -> dict[str, Any]:
        decision, result = self.evaluate_next_step(step)
        self.decisions.append(decision)

        if decision.status == "block":
            return {
                "status": "blocked",
                "decision": decision.as_dict(),
                "result": result,
                "executed": False,
            }

        if decision.status == "escalate":
            approved = approve_escalation(decision) if approve_escalation else False
            if not approved:
                return {
                    "status": "escalation_denied",
                    "decision": decision.as_dict(),
                    "result": result,
                    "executed": False,
                }

        execution_output = executor(step) if executor else {"ok": True, "mock_execution": True}
        self.session_steps.append(step)
        return {
            "status": "executed",
            "decision": decision.as_dict(),
            "result": result,
            "execution_output": execution_output,
            "executed": True,
        }

    def session_snapshot(self) -> dict[str, Any]:
        return {
            "prompt": self.prompt,
            "policy_template": self.policy_template_name,
            "session_steps": self.session_steps,
            "decisions": [item.as_dict() for item in self.decisions],
        }
