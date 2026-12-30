# SWRL rules for the BV704 assembly

[HRCA_BV704.ttl](HRCA_BV704.ttl) contains all 38 Semantic Web Rule Language (SWRL) rules. Open the ontology in Protégé to use them. No separate rule import is required.

The expressions below use the same rule IDs and predicate names as the ontology. Variables begin with `?`. All conditions joined by `^` must hold for the reasoner to infer the conclusion after `->`.

| Rules | Purpose |
|---|---|
| R1–R12 | [Human status reasoning](#human-status-reasoning) |
| R13–R20 | [Task description reasoning](#task-description-reasoning) |
| R21–R22 | [Basic capability reasoning](#basic-capability-reasoning) |
| R23–R25 | [Candidate execution agent reasoning](#candidate-execution-agent-reasoning) |
| R26–R38 | [Task decomposition and robot assistance action reasoning](#task-decomposition-and-robot-assistance-action-reasoning) |

## Human status reasoning

### R1 · Posture risk – Safe

```text
Human(?hm) ^ hasREBAScore(?hm, ?s) ^ swrlb:greaterThanOrEqual(?s, 1)
^ swrlb:lessThanOrEqual(?s, 3)
-> hasPostureRiskStatus(?hm, SafeStatus)
```

### R2 · Posture risk – Alert

```text
Human(?hm) ^ hasREBAScore(?hm, ?s) ^ swrlb:greaterThanOrEqual(?s, 4)
^ swrlb:lessThanOrEqual(?s, 7)
-> hasPostureRiskStatus(?hm, AlertStatus)
```

### R3 · Posture risk – Danger

```text
Human(?hm) ^ hasREBAScore(?hm, ?s) ^ swrlb:greaterThanOrEqual(?s, 8)
-> hasPostureRiskStatus(?hm, DangerStatus)
```

### R4 · Fatigue status – Safe

```text
Human(?hm) ^ hasFatigueLevel(?hm, Non-Fatigue)
-> hasFatigueStatus(?hm, SafeStatus)
```

### R5 · Fatigue status – Alert

```text
Human(?hm) ^ hasFatigueLevel(?hm, Transition-to-Fatigue)
-> hasFatigueStatus(?hm, AlertStatus)
```

### R6 · Fatigue status – Danger

```text
Human(?hm) ^ hasFatigueLevel(?hm, Fatigue)
-> hasFatigueStatus(?hm, DangerStatus)
```

### R7 · Overall human status when posture risk is Danger

```text
Human(?hm) ^ hasPostureRiskStatus(?hm, DangerStatus)
-> hasHumanStatus(?hm, DangerStatus)
```

### R8 · Overall human status when fatigue status is Danger

```text
Human(?hm) ^ hasFatigueStatus(?hm, DangerStatus)
-> hasHumanStatus(?hm, DangerStatus)
```

### R9 · Alert posture and safe fatigue status

```text
Human(?hm) ^ hasPostureRiskStatus(?hm, AlertStatus)
^ hasFatigueStatus(?hm, SafeStatus)
-> hasHumanStatus(?hm, AlertStatus)
```

### R10 · Safe posture and alert fatigue status

```text
Human(?hm) ^ hasPostureRiskStatus(?hm, SafeStatus)
^ hasFatigueStatus(?hm, AlertStatus)
-> hasHumanStatus(?hm, AlertStatus)
```

### R11 · Both indicators at alert level

```text
Human(?hm) ^ hasPostureRiskStatus(?hm, AlertStatus)
^ hasFatigueStatus(?hm, AlertStatus)
-> hasHumanStatus(?hm, AlertStatus)
```

### R12 · Both indicators at safe level

```text
Human(?hm) ^ hasPostureRiskStatus(?hm, SafeStatus)
^ hasFatigueStatus(?hm, SafeStatus)
-> hasHumanStatus(?hm, SafeStatus)
```

## Task description reasoning

### R13 · Identify the task target

```text
Component(?cp) ^ hasTaskForComponent(?cp, ?tk)
-> hasTaskTargetComponent(?tk, ?cp)
```

### R14 · Transfer key action

```text
Component(?cp) ^ hasTaskForComponent(?cp, ?tk)
^ hasComponentKeyAction(?cp, ?ka)
-> hasTaskKeyAction(?tk, ?ka)
```

### R15 · Transfer target relation

```text
Component(?cp) ^ hasTaskForComponent(?cp, ?tk)
^ hasComponentTargetRelation(?cp, ?tr)
-> hasTaskTargetRelation(?tk, ?tr)
```

### R16 · Transfer reference component

```text
Component(?cp) ^ hasTaskForComponent(?cp, ?tk)
^ hasComponentReferenceComponent(?cp, ?cp2)
-> hasTaskReferenceComponent(?tk, ?cp2)
```

### R17 · Transfer tool

```text
Component(?cp) ^ hasTaskForComponent(?cp, ?tk) ^ hasComponentTool(?cp, ?tl)
-> hasTaskTool(?tk, ?tl)
```

### R18 · Transfer weight

```text
Component(?cp) ^ hasTaskForComponent(?cp, ?tk) ^ hasComponentWeight(?cp, ?w)
-> requiresWeight(?tk, ?w)
```

### R19 · Transfer width

```text
Component(?cp) ^ hasTaskForComponent(?cp, ?tk) ^ hasComponentWidth(?cp, ?b)
-> requiresWidth(?tk, ?b)
```

### R20 · Match the task skill

```text
Task(?tk) ^ hasTaskKeyAction(?tk, ?ka) ^ hasKeyActionSkill(?ka, ?sk)
-> requiresTaskSkill(?tk, ?sk)
```

## Basic capability reasoning

### R21 · Static capability

The required width must fall within the agent’s handling range, including both limits. In the BV704 case, the range is 0–600 mm for Human1 and 10–85 mm for Robot1.

```text
Agent(?ag) ^ Task(?tk) ^ requiresTaskSkill(?tk, ?sk) ^ hasSkill(?ag, ?sk)
^ requiresWeight(?tk, ?w) ^ hasMaxPayload(?ag, ?p)
^ swrlb:greaterThanOrEqual(?p, ?w) ^ requiresWidth(?tk, ?b)
^ hasMinWidth(?ag, ?mmin) ^ hasMaxWidth(?ag, ?mmax)
^ swrlb:greaterThanOrEqual(?b, ?mmin) ^ swrlb:lessThanOrEqual(?b, ?mmax)
-> hasStaticCapability(?ag, ?tk)
```

### R22 · Dynamic capability

```text
Agent(?ag) ^ Task(?tk) ^ hasTaskTargetComponent(?tk, ?cp)
^ hasReachableByAgent(?cp, ?ag)
-> hasDynamicCapability(?ag, ?tk)
```

## Candidate execution agent reasoning

### R23 · Human task eligibility with safe status

```text
Agent(?ag) ^ Human(?ag) ^ Task(?tk) ^ hasStaticCapability(?ag, ?tk)
^ hasDynamicCapability(?ag, ?tk) ^ hasHumanStatus(?ag, SafeStatus)
-> canPerformTask(?ag, ?tk)
```

### R24 · Human task eligibility with alert status

```text
Agent(?ag) ^ Human(?ag) ^ Task(?tk) ^ hasStaticCapability(?ag, ?tk)
^ hasDynamicCapability(?ag, ?tk) ^ hasHumanStatus(?ag, AlertStatus)
-> canPerformTask(?ag, ?tk)
```

### R25 · Robot task eligibility

```text
Agent(?ag) ^ Robot(?ag) ^ Task(?tk) ^ hasStaticCapability(?ag, ?tk)
^ hasDynamicCapability(?ag, ?tk)
-> canPerformTask(?ag, ?tk)
```

## Task decomposition and robot assistance action reasoning

### R26 · Place template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Place)
-> hasActionTemplate(?tk, AAT_Place)
```

### R27 · Insert template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Insert)
-> hasActionTemplate(?tk, AAT_Insert)
```

### R28 · Align template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Align)
-> hasActionTemplate(?tk, AAT_Align)
```

### R29 · Mate template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Mate)
-> hasActionTemplate(?tk, AAT_Mate)
```

### R30 · Slide template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Slide)
-> hasActionTemplate(?tk, AAT_Slide)
```

### R31 · Screw template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Screw)
-> hasActionTemplate(?tk, AAT_Screw)
```

### R32 · Nut template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Nut)
-> hasActionTemplate(?tk, AAT_Nut)
```

### R33 · Rivet template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Rivet)
-> hasActionTemplate(?tk, AAT_Rivet)
```

### R34 · Clip template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Clip)
-> hasActionTemplate(?tk, AAT_Clip)
```

### R35 · Glue template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Glue)
-> hasActionTemplate(?tk, AAT_Glue)
```

### R36 · Weld template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Weld)
-> hasActionTemplate(?tk, AAT_Weld)
```

### R37 · Apply template

```text
Task(?tk) ^ hasTaskKeyAction(?tk, KA_Apply)
-> hasActionTemplate(?tk, AAT_Apply)
```

### R38 · Robot capability for an action within a human-executable task

`canPerformAction` identifies actions within the robot’s capability. For T1 and T5–T14, `hasAssistanceOption` lists Approach, Grasp and Move. R38 also identifies Place as an action the robot can perform for T1, where the robot is eligible to execute the entire task.

```text
Human(?hm) ^ Task(?tk) ^ canPerformTask(?hm, ?tk) ^ hasAction(?tk, ?at)
^ Action(?at) ^ requiresActionSkill(?at, ?sk) ^ Robot(?rb)
^ hasSkill(?rb, ?sk) ^ requiresWeight(?tk, ?w) ^ hasMaxPayload(?rb, ?p)
^ swrlb:greaterThanOrEqual(?p, ?w) ^ requiresWidth(?tk, ?b)
^ hasMinWidth(?rb, ?mmin) ^ hasMaxWidth(?rb, ?mmax)
^ swrlb:greaterThanOrEqual(?b, ?mmin) ^ swrlb:lessThanOrEqual(?b, ?mmax)
^ hasDynamicCapability(?rb, ?tk)
-> canPerformAction(?rb, ?at)
```
