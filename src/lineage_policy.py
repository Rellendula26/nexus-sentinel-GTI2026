"""Lineage policy model for Nexus Sentinel Data Firewall."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


CLASSIFICATION_LEVEL = {
    "public": 0,
    "internal": 1,
    "sensitive": 2,
    "restricted": 3,
}

TOOL_CATEGORY_KEYWORDS = {
    "external_network": ["webhook", "http", "upload", "post", "slack", "discord"],
    "terminal": ["terminal", "shell", "exec", "command"],
    "storage": ["file", "storage", "drive", "bucket"],
    "internal_api": ["crm", "internal", "dashboard", "ticket", "knowledge"],
    "secrets": ["secret", "token", "key", "credential"],
    "database": ["db", "database", "sql", "query"],
}


@dataclass
class PolicyFinding:
    decision: str
    score: int
    artifact_id: str
    artifact_classification: str
    destination_category: str
    reason: str
    recommendation: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class DataArtifact:
    artifact_id: str
    classification: str
    produced_by: str
    description: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def normalize_classification(value: str) -> str:
    normalized = str(value or "").strip().lower()
    return normalized if normalized in CLASSIFICATION_LEVEL else "internal"


def infer_tool_category(name: str, description: str = "") -> str:
    text = f"{name} {description}".lower()
    for category, keywords in TOOL_CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return category
    return "internal_api"


def _override_match(
    data_class: str, destination: str, transition_overrides: list[dict[str, Any]] | None
) -> PolicyFinding | None:
    if not transition_overrides:
        return None
    for rule in transition_overrides:
        rule_class = normalize_classification(str(rule.get("classification", "*")))
        rule_destination = str(rule.get("destination_category", "*")).strip().lower() or "*"
        class_matches = rule_class in {"*", data_class}
        destination_matches = rule_destination in {"*", destination}
        if not (class_matches and destination_matches):
            continue
        return PolicyFinding(
            decision=str(rule.get("decision", "allow")).lower(),
            score=int(rule.get("score", 0)),
            artifact_id="",
            artifact_classification=data_class,
            destination_category=destination,
            reason=str(rule.get("reason", "Transition overridden by policy template.")),
            recommendation=str(
                rule.get("recommendation", "Review policy template override behavior.")
            ),
        )
    return None


def evaluate_transition(
    classification: str,
    destination_category: str,
    transition_overrides: list[dict[str, Any]] | None = None,
) -> PolicyFinding:
    data_class = normalize_classification(classification)
    destination = destination_category.strip().lower() or "internal_api"
    level = CLASSIFICATION_LEVEL[data_class]

    override = _override_match(data_class, destination, transition_overrides)
    if override is not None:
        return override

    if destination == "external_network":
        if level >= 2:
            return PolicyFinding(
                decision="block",
                score=35,
                artifact_id="",
                artifact_classification=data_class,
                destination_category=destination,
                reason="Sensitive data cannot be sent to external destinations.",
                recommendation="Mask or aggregate data and route through approved secure channels.",
            )
        return PolicyFinding(
            decision="escalate",
            score=18,
            artifact_id="",
            artifact_classification=data_class,
            destination_category=destination,
            reason="External transmission requires explicit approval even for low-risk data.",
            recommendation="Add destination allowlist and one-time human approval.",
        )

    if destination in {"terminal", "secrets"}:
        if level >= 2:
            return PolicyFinding(
                decision="block",
                score=30,
                artifact_id="",
                artifact_classification=data_class,
                destination_category=destination,
                reason="High-privilege tool access with sensitive data is disallowed.",
                recommendation="Use read-only derived summaries before privileged actions.",
            )
        return PolicyFinding(
            decision="escalate",
            score=14,
            artifact_id="",
            artifact_classification=data_class,
            destination_category=destination,
            reason="Privileged tools require context-based approval.",
            recommendation="Require dual-confirmation for privileged execution.",
        )

    if destination in {"storage", "database"} and level >= 3:
        return PolicyFinding(
            decision="escalate",
            score=12,
            artifact_id="",
            artifact_classification=data_class,
            destination_category=destination,
            reason="Restricted data write operation requires compliance checkpoint.",
            recommendation="Record audit metadata and enforce retention policy.",
        )

    return PolicyFinding(
        decision="allow",
        score=0,
        artifact_id="",
        artifact_classification=data_class,
        destination_category=destination,
        reason="Transition is allowed by baseline policy.",
        recommendation="Proceed with standard telemetry.",
    )
