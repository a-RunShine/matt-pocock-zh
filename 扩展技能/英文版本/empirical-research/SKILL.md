---
name: empirical-research
description: Evaluate a proposed feature, design, technical approach, or product idea against confirmed project principles and measurable goals using reproducible evidence. Use when choosing between alternatives, investigating an uncertain premise, or checking whether an improvement actually happened.
---

# Empirical research

Cloud-compatible independent implementation inspired by Lauren Tan's public description of /empirical-research (https://x.com/poteto/status/2137630422595231887); not the author's original skill.

## Form a falsifiable question
1. Locate the project's goals, design principles, constraints and current state. If absent, call out the gap and use only explicitly stated requirements; propose provisional criteria if needed.
2. State the hypothesis, alternative explanations, what observation would refute each, and the decision the result will change. Do not test a proxy and silently equate it with user value.
3. Gather current primary evidence: the actual implementation, official documentation, reproducible behavior, measurements or user feedback. Cite sources with dates and scope. Flag assumptions, missing information and contradictions; distinguish direct observation from interpretation.

## Test alternatives
4. Choose the smallest feasible safe experiment, prototype or benchmark that separates alternatives. Compare at least one baseline under the same inputs and environment; include an adversarial or failure case. Specify sample size, measurement method and success/stop criteria before testing when practical.
5. Execute within the user's authorized scope using available tools. For code, run observable behavior through the real entry point; for interfaces, inspect rendered interaction rather than only code. Separate real-device, browser, simulated and unit-test evidence. Use read-only evidence or isolated fixtures where live actions could alter records or affect others. If testing is blocked, state the blocker and leave the claim unverified. Never invent results.
6. Compare findings against the relevant goal thresholds and principles. Report uncertainty and tradeoffs; distinguish a plausible recommendation from a demonstrated result. Reject unnecessary work when evidence does not support it.

## Report and hand off
Return the question, decision, evidence table (method, expected, observed, confidence, limitations), relevant goals/principles, smallest next action, and any reproducible commands or verified artifacts. Save a scoped research note only when requested or part of an established project workflow. Do not use research as authorization to publish, spend, grant access, contact others, or perform consequential live writes.
