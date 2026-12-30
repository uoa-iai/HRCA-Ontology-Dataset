# Simulation dataset

Select a profile in [profiles.csv](profiles.csv). Identify each task by `ProfileID` and `TaskID`. All durations are in seconds.

| Field | Meaning |
|---|---|
| `EventStage` | S1, S2 and S3 denote the first, middle and final thirds of the initial makespan. |
| `EventType` | E1 denotes a change in fatigue, E2 a change in postural risk and E3 unplanned rework. |
| `OSLevel`, `CVLevel` | Bands for `ActualOrderStrength` and `DurationCV` in `instance.json`. |
| `RequiresRobotPreAssist` | A true value indicates optional robot assistance. |
| `DatasetSeed` | A null seed identifies a stored profile. |

Missing values appear as JSON `null` or blank CSV cells. A tool value of `None` means no tool is required.

## Duration checks

Six recorded durations fall outside the nominal ranges for Place (2–5 s) and Screw (7–14 s).

| Operation | Tasks and recorded durations (s) |
|---|---|
| Place | G5/T18 (5.988), G5/T35 (6.008), G7/T35 (5.672) |
| Screw | G7/T13 (6.806), G7/T43 (6.628), G7/T47 (6.694) |

`RobotSupportDuration` represents the total duration of the Approach, Grasp and Move actions, with an allowable range of 2–6 s. The individual action durations are recorded in `RobotAtomicActions`. If deducting it from `CycleTime`, exclude the 15 options below to keep human task durations positive. Retain the unassisted tasks.

| Profile | Affected tasks |
|---|---|
| G2 | T4, T11, T25 |
| G11 | T8, T20, T40, T41, T79, T89, T95 |
| G12 | T45, T53, T54, T65, T91 |

The original durations are preserved. Running `python -m generator --check --strict` lists both sets of exceptions and returns a nonzero exit status.
