---
name: project-goals
description: Define, measure, and review project and subsystem goals. Use when planning a project, setting product success criteria or definition of done, selecting metrics, or deciding whether a shipped change achieved its intended outcome.
---

# Project goals

Cloud-compatible independent implementation inspired by Lauren Tan's public description of /project-goals (https://x.com/poteto/status/2137630422595231887); not the author's original skill.

## Build a goals contract
1. Read the confirmed user outcome, project scope, current design principles, and actual product state. Separate user value from activity counts, implementation tasks, and vanity metrics.
2. Propose a small set of project-level outcomes, then link subsystem goals to the outcome each supports. Identify non-goals and constraints. For each goal, specify:
   - observable behavior or metric, population and conditions;
   - baseline and measurement method, date and evidence; mark unmeasured values unknown;
   - success threshold, evaluation window and why that threshold matters;
   - guardrails (quality, safety, cost, accessibility, latency or other relevant regressions);
   - acceptance procedure including a falsifying case, responsible reviewer, and next check.
3. Prefer metrics directly tied to usefulness. For example, verify an actual user can load the correct semester's courses rather than counting new endpoint calls. Name any proxy and its limitations. Do not invent a baseline, target, or user decision to make a table look complete.
4. Ask only for unresolved product tradeoffs that change acceptance thresholds. Mark provisional targets as proposed; record confirmed ones separately. If asked to save the goals, use the project's existing goals/specification document, or a clearly scoped goals document, without modifying unrelated files.

## Review and update
- Compare measured results against the accepted baseline and success thresholds under equivalent conditions. Inspect the user-facing artifact and guardrails as well as tests or logs.
- Report each goal as met, not met, or not measured; distinguish simulation from real use. State remaining risks and the next measurement or experiment.
- If a metric rewards the wrong behavior, propose a correction with evidence, not silent goalpost movement.

For decisions about whether a feature advances the goals, use empirical-research. For durable tradeoffs, use design-principles. Do not turn metrics into permission for external actions or new data collection.
