---
name: design-principles
description: Define or revise durable project-specific design principles that guide agent judgment. Use when establishing a project's decision rules, resolving recurring UX or architecture tradeoffs, or auditing a proposed change against existing principles.
---

# Design principles

Cloud-compatible independent implementation inspired by Lauren Tan's public description of /design-principles (https://x.com/poteto/status/2137630422595231887); not the author's original skill.

## Establish the decision rules
1. Locate the project's existing design documents, specifications, constraints, tests, and accepted or rejected decisions. Respect existing conventions and distinguish confirmed facts from inferred preferences.
2. Find recurring decisions where reasonable alternatives compete. If evidence is missing, ask only the smallest question that would change the rule. Prefer a concrete choice between cases over abstract values.
3. Draft a compact set of rules. Each must identify a trigger, preferred decision, reason tied to the user outcome, exception, and observable check. Record conflicts and precedence. Avoid slogans, stack-specific advice without context, and invented user intent.
4. Ask for confirmation on genuinely unresolved tradeoffs. Mark provisional rules as draft instead of presenting them as accepted. If requested to persist project guidance, use the project's existing documentation location; otherwise return the proposed set with evidence. Do not modify unrelated projects or global settings.

## Apply or revise
- For a proposal, name which principles apply; compare alternatives against them. Explain which rule materially changes the recommendation and why.
- A principle should survive several features. If a rule can be enforced deterministically, propose a test, type or lint rather than repeating prose. Do not create enforcement changes beyond the requested scope.
- When evidence contradicts a principle, record the counterexample and recommend a narrowly scoped revision. Do not silently rewrite accepted rules to justify a chosen solution.

## Handoff
Return the decision rules, explicit remaining tradeoffs, examples showing how to apply them, and their document location if saved. Pair with project-goals for measurable outcomes and empirical-research when a decision rests on an untested assumption. Never treat a design principle as authorization to spend, publish, send, access new data, or bypass security.
