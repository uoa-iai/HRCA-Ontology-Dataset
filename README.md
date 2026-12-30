# Dynamic scheduling for human–robot collaborative assembly

This repository provides the simulation profiles and BV704 ball-valve ontology used to study how rescheduling affects the timing of assembly tasks and robot assistance.

## Simulation dataset

The [12 profiles](dataset/profiles.csv) contain 30, 50 or 100 tasks each. Each folder includes the complete input (`instance.json`), task data (`tasks.csv`) and assembly dependency graph (`edges.csv`). See the [dataset notes](dataset/README.md) for event codes, field definitions and duration exceptions.

## Usage

Use Python 3.10 or later from the repository root. No additional packages are required.

```bash
python -m generator --check
python -m generator
```

The first command checks all 12 profiles. The second builds a copy in `build/dataset/` using stored profiles and fixed seeds.

## BV704 ontology and SWRL rules

Open [HRCA_BV704.ttl](ontology/HRCA_BV704.ttl) in Protégé. The ontology describes 14 physical components and 17 assembly tasks. It includes [38 SWRL rules](ontology/SWRL_Rules.md) for reasoning about human states, task requirements, agent eligibility and robot assistance.

For T1 and T5–T14, the full assistance sequence takes 4.00 s. Approach takes 1.50 s, Grasp 1.00 s and Move 1.50 s. For T1, the robot can also execute the entire task directly.
