"""Apply the same schema, graph and duration checks to all profiles."""

import math

from .dataset_generator import (
    ACTION_FIELDS,
    DESIGN_FIELDS,
    DISPLAY,
    EDGE_FIELDS,
    OS_BAND,
    PROFILES,
    RANGES,
    SUPPORT_RANGE,
    TASK_FIELDS,
    band,
)
from .graph_metrics import graph_metrics


def validate_profile(instance, name):
    """Reject inconsistent inputs and return duration exceptions for review."""
    meta = instance["profile_metadata"]
    tasks, edges = instance["tasks"], instance["edges"]
    n, topology, *levels = PROFILES[int(name[1:]) - 1]
    expected = [DISPLAY.get(topology, topology), OS_BAND[topology], *levels]
    if (
        meta["ProfileID"] != name
        or instance["N"] != n
        or len(tasks) != n
        or [meta[k] for k in DESIGN_FIELDS] != expected
    ):
        raise ValueError(f"{name}: inconsistent scenario metadata")
    if {t["TaskID"] for t in tasks} != {f"T{i}" for i in range(1, n + 1)}:
        raise ValueError(f"{name}: inconsistent task IDs")
    for records, fields in ((tasks, TASK_FIELDS), (edges, EDGE_FIELDS)):
        if any(set(row) != set(fields) or row["ProfileID"] != name for row in records):
            raise ValueError(f"{name}: inconsistent fields or profile ID")
    metrics = graph_metrics(tasks, edges)
    for key, value in metrics.items():
        if not math.isclose(value, meta[key], abs_tol=1e-8):
            raise ValueError(f"{name}: inconsistent {key}")
    flexibility = sum(t["HumanEligible"] + t["RobotEligible"] for t in tasks) / n
    human = [t for t in tasks if t["HumanEligible"]]
    assistance = sum(bool(t["RobotAtomicActions"]) for t in human) / len(human)
    if (
        not math.isclose(meta["ActualAverageFlexibility"], flexibility)
        or not math.isclose(meta["ActualRobotPreAssistRatio"], assistance)
        or band(flexibility, 1.3, 1.5) != meta["FlexibilityLevel"]
        or band(assistance, 0.35, 0.65) != meta["AssistanceLevel"]
        or band(metrics["DurationCV"], 0.1, 0.3) != meta["CVLevel"]
        or band(metrics["ActualOrderStrength"], 0.3, 0.7) != meta["OSLevel"]
    ):
        raise ValueError(f"{name}: inconsistent factor levels")

    outside, residual = [], []
    for task in tasks:
        tid = task["TaskID"]
        key = f"{name}/{tid}"
        duration = task["CycleTime"]
        lo, hi = RANGES[task["KeyAction"]]
        if not math.isfinite(duration) or not (
            task["HumanEligible"] or task["RobotEligible"]
        ):
            raise ValueError(f"{key}: invalid task")
        if not lo <= duration <= hi:
            outside.append(key)
        steps = task["RobotAtomicActions"]
        support = task["RobotSupportDuration"]
        if bool(steps) != task["RequiresRobotPreAssist"] or not math.isclose(
            sum(a["Duration"] for a in steps), support, abs_tol=1e-8
        ):
            raise ValueError(f"{key}: inconsistent assistance duration or flag")
        if not steps:
            continue
        if (
            not task["HumanEligible"]
            or not SUPPORT_RANGE[0] <= support <= SUPPORT_RANGE[1]
            or [a["AtomicAction"] for a in steps] != ["Approach", "Grasp", "Move"]
        ):
            raise ValueError(f"{key}: invalid assistance sequence")
        if support >= duration:
            residual.append(key)
        for j, step in enumerate(steps, 1):
            if (
                set(step) != set(ACTION_FIELDS)
                or step["ProfileID"] != name
                or step["TaskID"] != tid
                or step["SequenceOrder"] != j
                or step["AtomicActionID"] != f"AA_{tid}_{j:02}_{step['AtomicAction']}"
                or step["Duration"] <= 0
            ):
                raise ValueError(f"{key}: invalid assistance action {j}")
    return outside, residual
