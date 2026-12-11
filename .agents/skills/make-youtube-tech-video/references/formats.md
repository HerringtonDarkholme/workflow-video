# Technology video formats

Choose one primary spine. A format is defined by the viewer's promised outcome, not by the raw source.

## Paper explainer

Use:

```text
engineering or scientific problem
-> failed intuition
-> concept
-> mechanism
-> evidence or guarantee
-> assumptions and limits
-> practical consequence
```

Read `paper-explainer.md`. Preserve theorem conditions, evidence type, and the boundary between the paper and a topical hook.

## AI or technology concept

Use:

```text
confusing phenomenon or decision
-> common but incomplete mental model
-> causal mechanism
-> concrete example or trace
-> trade-offs and failure modes
-> when the model is useful
```

Define overloaded terms. Separate model capability, product behavior, implementation choice, and marketing label. Do not convert benchmark results into universal user experience.

## Tool guide

Use:

```text
real job to be done
-> prerequisites and version
-> smallest successful path
-> one realistic task
-> failure and recovery
-> limits and fit
-> reproducible checklist
```

Show a real state change, not a feature tour. Keep commands, files, and UI readable. Record environment and version. If setup is lengthy, move reference details to chapters or companion material rather than hiding required steps.

## Tool review or comparison

Use:

```text
decision and audience
-> declared criteria
-> equivalent tasks and setup
-> evidence per criterion
-> trade-offs
-> recommendation by user profile
```

Separate sponsored access, opinion, vendor claims, observed behavior, and measured results. Use the same task and conditions across candidates. Do not use a single polished demo as a benchmark.

## Source-code analysis

Use:

```text
observable behavior or bug
-> entry point
-> call path
-> state/data transformation
-> key abstraction
-> trade-off or historical reason
-> consequence for users or contributors
```

Pin the commit/tag and show the repository path. Reveal code in dependency order and keep only the lines required to follow the mechanism. Distinguish what maintainers state from what the code suggests. Recheck the current branch before implying the design still exists.

## Engineering case study

Use:

```text
context and constraint
-> previous system
-> failure or pressure
-> intervention
-> measured outcome
-> confounders and remaining problems
-> transferable lesson with conditions
```

Do not turn one organization's outcome into a universal best practice. Name scale, team, traffic, cost, and time window when they matter.

## Hybrid rule

Write the episode contract as:

```text
This is primarily a <format>. It uses <secondary format> only to answer <specific question>.
```

If the title promises a review but the body is a tutorial, or promises source analysis but mainly summarizes docs, return to Direction and fix the contract.
