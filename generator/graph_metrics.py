"""Recompute graph statistics from task durations and actual precedence edges."""

import statistics
from collections import Counter


def graph_metrics(tasks, edges):
    ids = [t["TaskID"] for t in tasks]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate task IDs")
    duration = {t["TaskID"]: float(t["CycleTime"]) for t in tasks}
    if any(value <= 0 for value in duration.values()):
        raise ValueError("Nonpositive task duration")
    pred = {tid: set() for tid in ids}
    succ = {tid: set() for tid in ids}
    pairs = set()
    for e in edges:
        p, s = e["Predecessor"], e["Successor"]
        if p not in pred or s not in pred or p == s or (p, s) in pairs:
            raise ValueError(f"Invalid or duplicate edge: {p}->{s}")
        pairs.add((p, s))
        pred[s].add(p)
        succ[p].add(s)
    ancestors, finish, depth = {}, {}, {}
    order = []
    unique_order = True
    while len(order) < len(ids):
        ready = [tid for tid in ids if tid not in finish and pred[tid] <= finish.keys()]
        if not ready:
            raise ValueError("Cyclic ADG")
        unique_order = unique_order and len(ready) == 1
        for tid in ready:
            ancestors[tid] = set().union(*(ancestors[p] | {p} for p in pred[tid]))
            finish[tid] = duration[tid] + max(
                (finish[p] for p in pred[tid]), default=0.0
            )
            depth[tid] = 1 + max((depth[p] for p in pred[tid]), default=0)
            order.append(tid)
    reduced = [
        (p, s)
        for p, s in pairs
        if not any(p in ancestors[q] for q in pred[s] if q != p)
    ]
    indegrees = Counter(s for _, s in reduced)
    outdegrees = Counter(p for p, _ in reduced)
    relations = sum(len(a) for a in ancestors.values())
    n = len(ids)
    return {
        "DirectEdgeCount": len(edges),
        "TransitiveRelationCount": relations,
        "ActualOrderStrength": relations / (n * (n - 1) / 2) if n > 1 else 0.0,
        "CriticalPathLength": max(finish.values(), default=0.0),
        "DurationCV": statistics.pstdev(duration.values())
        / statistics.mean(duration.values()),
        "GraphDepth": max(depth.values(), default=0),
        "MaxLayerWidth": max(Counter(depth.values()).values(), default=0),
        "UniqueTopologicalOrder": unique_order,
        "TransitiveReductionEdgeCount": len(reduced),
        "JoinNodeCount": sum(v > 1 for v in indegrees.values()),
        "ForkNodeCount": sum(v > 1 for v in outdegrees.values()),
    }
