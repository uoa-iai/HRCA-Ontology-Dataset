"""Profile definitions and deterministic generation for the HRCA benchmark."""

import itertools
import random
import statistics

from .graph_metrics import graph_metrics

# Size, combined OS/topology factor, CV, flexibility, assistability, stage, event.
PROFILES = [
    (30, "Shallow-wide", "Low", "Low", "Low", "S1", "E1"),
    (30, "Shallow-wide", "High", "High", "High", "S2", "E2"),
    (30, "Deep-narrow", "Low", "Low", "Low", "S3", "E3"),
    (30, "Mixed", "Low", "High", "Medium", "S2", "E1"),
    (50, "Mixed", "Medium", "Medium", "Medium", "S1", "E1"),
    (50, "Dense-mesh", "Low", "Medium", "High", "S2", "E2"),
    (50, "Mixed", "Medium", "High", "High", "S1", "E2"),
    (50, "Deep-narrow", "High", "High", "High", "S1", "E2"),
    (50, "Shallow-wide", "Medium", "Medium", "Low", "S3", "E3"),
    (100, "Deep-narrow", "Low", "Low", "Low", "S2", "E3"),
    (100, "Shallow-wide", "High", "High", "High", "S3", "E1"),
    (100, "Dense-mesh", "High", "High", "High", "S3", "E3"),
]
RELEASE_SUPPORT_MAX = 4
DISPLAY = {"Mixed": "Interconnected", "Dense-mesh": "Interconnected"}
RANGES = {"Place": (2, 5), "Insert": (3, 10), "Screw": (7, 14), "Apply": (3, 7)}
OS_BAND = {
    "Shallow-wide": "Low",
    "Deep-narrow": "High",
    "Dense-mesh": "High",
    "Mixed": "Medium",
}


def band(v, low, high):
    return "Low" if v < low else "High" if v > high else "Medium"


def coverage():
    profiles = [(p[0], DISPLAY.get(p[1], p[1]), *p[2:]) for p in PROFILES]
    return sum(
        len({(p[i], p[j]) for p in profiles})
        for i, j in itertools.combinations(range(7), 2)
    )


def graph(n, topology, rng):
    # Deep narrow: one long backbone, parallel short side paths; dense mesh:
    # many narrow layers joined by complete bipartite edges. Mixed: serial
    # synchronization between clusters of short parallel chains. Shallow-wide:
    # parallel short branches, common source and sink.
    ids = list(range(n))
    rng.shuffle(ids)
    es = set()

    def link(a, b):
        es.add((a, b))

    def connect(a, b):
        for x in a:
            for y in b:
                link(x, y)

    if topology == "Shallow-wide":
        # Parallel branches, source/sink; shallow depth ~6-9 for all sizes.
        source, sink = ids[0], ids[-1]
        middle = ids[1:-1]
        width = max(4, round(n / 7))
        for seq in [middle[i::width] for i in range(width)]:
            for a, b in zip([source] + seq, seq + [sink]):
                link(a, b)
    elif topology == "Deep-narrow":
        # Isolated two-way splits in a predominantly sequential backbone.
        p = 0
        prev = []
        while p < n:
            size = 2 if p % 7 == 2 and p + 1 < n else 1
            layer = ids[p : p + size]
            connect(prev, layer)
            prev = layer
            p += size
    elif topology == "Dense-mesh":
        # Wide enough for actual joins/forks, many cross-layer dependencies.
        layers = [ids[i : i + 3] for i in range(0, n, 3)]
        for a, b in itertools.pairwise(layers):
            connect(a, b)
    else:
        # Two partially ordered clusters with synchronization. Local parallel
        # chains yield lower OS than a chain, while serial cluster boundaries
        # keep the graph connected.
        half = n // 2
        groups = [ids[:half], ids[half:]]
        endpoints = []
        for g in groups:
            branches = [g[i::4] for i in range(4)]
            for b in branches:
                for a, c in itertools.pairwise(b):
                    link(a, c)
            endpoints.append(([b[0] for b in branches], [b[-1] for b in branches]))
        connect(endpoints[0][1], endpoints[1][0])
    return [
        {"Predecessor": f"T{a + 1}", "Successor": f"T{b + 1}"} for a, b in sorted(es)
    ]


TASK_FIELDS = (
    "ProfileID",
    "TaskID",
    "KeyComponent",
    "KeyAction",
    "TargetRelation",
    "ReferenceComponent",
    "MainParameters",
    "CycleTime",
    "ReleaseTime",
    "HumanEligible",
    "RobotEligible",
    "Tool",
    "AssistTool",
    "RepetitionCount",
    "RequiresRobotPreAssist",
    "RobotSupportDuration",
    "RobotAtomicActions",
)
EDGE_FIELDS = ("ProfileID", "Predecessor", "Successor")
ACTION_FIELDS = (
    "ProfileID",
    "TaskID",
    "AtomicActionID",
    "SequenceOrder",
    "AtomicAction",
    "Duration",
    "Robot",
    "Role",
)
DESIGN_FIELDS = (
    "TopologyClass",
    "OSLevel",
    "CVLevel",
    "FlexibilityLevel",
    "AssistanceLevel",
    "EventStage",
    "EventType",
)


def format_profile(instance):
    """Represent all profiles with the same fields. Missing case details stay null."""
    source = instance["profile_metadata"]
    name = source["ProfileID"]
    tasks = []
    for row in instance["tasks"]:
        task = {key: row.get(key) for key in TASK_FIELDS}
        task_id = task["TaskID"]
        steps = []
        for order, action in enumerate(row["RobotAtomicActions"], 1):
            action_id = f"AA_{task_id}_{order:02}_{action['AtomicAction']}"
            steps.append(
                {
                    "ProfileID": name,
                    "TaskID": task_id,
                    "AtomicActionID": action_id,
                    "SequenceOrder": order,
                    "AtomicAction": action["AtomicAction"],
                    "Duration": action["Duration"],
                    "Robot": action.get("Robot"),
                    "Role": action.get("Role"),
                }
            )
        task["RobotAtomicActions"] = steps
        tasks.append(task)
    edges = [{k: e[k] for k in EDGE_FIELDS} for e in instance["edges"]]
    metadata = {
        "ProfileID": name,
        **{k: source[k] for k in DESIGN_FIELDS},
        "DatasetSeed": source.get("DatasetSeed"),
        "ActualAverageFlexibility": source["ActualAverageFlexibility"],
        "ActualRobotPreAssistRatio": source["ActualRobotPreAssistRatio"],
        **graph_metrics(tasks, edges),
    }
    return {
        "N": len(tasks),
        "profile_metadata": metadata,
        "tasks": tasks,
        "edges": edges,
    }


def create_profile(i, seed=20260517, *, support_max=RELEASE_SUPPORT_MAX):
    support_min, upper = SUPPORT_RANGE
    if not support_min <= support_max <= upper:
        raise ValueError(
            f"support_max must be between {support_min} and {upper} s."
        )
    if i not in SEEDED_IDS:
        raise ValueError("This profile uses stored inputs.")
    n, top, cv, flex, assist, stage, event = PROFILES[i - 1]
    rng = random.Random(seed + i * 1009)
    # BV704 mix: 1 Place, 11 Insert, 2 Screw, 3 Apply. Low CV uses
    # common neighborhood near 7 s for non-Place tasks; exact BV704 mix
    # is not required. The duration bounds are given in RANGES.
    counts = [max(1, round(n / 17)), round(n * 11 / 17), round(n * 2 / 17)]
    if cv == "Low":
        counts[0] = 1
        counts[1] = n - 1 - counts[2] - max(1, round(n * 3 / 17))
    actions = (
        ["Place"] * counts[0]
        + ["Insert"] * counts[1]
        + ["Screw"] * counts[2]
        + ["Apply"] * (n - sum(counts))
    )
    rng.shuffle(actions)
    for attempt in range(3000):
        ds = []
        for a in actions:
            lo, hi = RANGES[a]
            if cv == "Low":
                d = rng.uniform(max(lo, min(hi, 6.85)), min(hi, max(lo, 7.05)))
            elif cv == "Medium":
                d = rng.uniform(max(lo, min(hi, 6)), min(hi, max(lo, 8.5)))
            else:
                d = rng.uniform(lo, hi)
            ds.append(round(d, 4))
        cvval = statistics.pstdev(ds) / statistics.mean(ds)
        if band(cvval, 0.1, 0.3) == cv:
            break
    else:
        raise RuntimeError(("duration CV", i, cv, cvval))
    # All tasks are human-eligible. A subset can also be assigned to the robot.
    k = round(n * {"Low": 0.2, "Medium": 0.4, "High": 0.7}[flex])
    perm = list(range(n))
    rng.shuffle(perm)
    both = set(perm[:k])
    h = list(range(n))
    # Leave at least 0.1 s for the human when sampling an assistance option.
    candidates = [j for j in h if ds[j] > support_min + 0.1]
    rng.shuffle(candidates)
    acount = round(len(h) * {"Low": 0.25, "Medium": 0.5, "High": 0.75}[assist])
    selected = set(candidates[:acount])
    assert len(selected) == acount
    tasks = []
    for j, a in enumerate(actions):
        d = 0.0
        if j in selected:
            d = round(
                rng.uniform(support_min, min(support_max, ds[j] - 0.1)), 4
            )
        tasks.append(
            {
                "ProfileID": f"G{i}",
                "TaskID": f"T{j + 1}",
                "KeyAction": a,
                "CycleTime": ds[j],
                "HumanEligible": True,
                "RobotEligible": j in both,
                "Tool": "Wrench"
                if a == "Screw"
                else "Shaft"
                if a == "Insert" and j % 3 == 0
                else "None",
                "AssistTool": "None",
                "RobotSupportDuration": d,
                "RequiresRobotPreAssist": bool(d),
                "RobotAtomicActions": [
                    {"ProfileID": f"G{i}", "AtomicAction": a1, "Duration": d / 3}
                    for a1 in ("Approach", "Grasp", "Move")
                ]
                if d
                else [],
                "RepetitionCount": 1,
                "ReleaseTime": 0.0,
            }
        )
    edges = [{"ProfileID": f"G{i}", **edge} for edge in graph(n, top, rng)]
    m = {
        "ProfileID": f"G{i}",
        "TopologyClass": DISPLAY.get(top, top),
        "OSLevel": OS_BAND[top],
        "CVLevel": cv,
        "FlexibilityLevel": flex,
        "AssistanceLevel": assist,
        "EventStage": stage,
        "EventType": event,
        "ActualAverageFlexibility": 1 + len(both) / n,
        "ActualRobotPreAssistRatio": len(selected) / len(h),
        "DatasetSeed": seed + i * 1009,
    }
    return format_profile(
        {
            "N": n,
            "profile_metadata": m,
            "tasks": tasks,
            "edges": edges,
        }
    )
