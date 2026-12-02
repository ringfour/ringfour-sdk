---
title: Run and inspect finite operations
description: Understand submission, result observation, cancellation, and uncertain outcomes.
---

The SDK represents accepted navigation, routes, joint trajectories, and tool moves as operations. The exact resources and admitted commands depend on the robot profile and the Agent's authorization and safety policy.

| Need | Use |
|---|---|
| Start work and get a handle | `robot.start_navigation(goal)`, `robot.start_route(waypoints)`, or `control.start_trajectory(trajectory)` |
| Observe progress | `operation.updates()` or `operation.get_status()` |
| Wait for a typed outcome | `operation.result(timeout=...)` |
| Request cancellation | `operation.cancel()` |
| Release an operation scope | `operation.close()` or context exit |

## Use timeouts deliberately

`result(timeout=...)` limits observation. A `WaitTimeout` means the caller stopped waiting. The operation may continue. The blocking conveniences, such as `navigate_to(..., timeout=...)`, request cancellation and wait for bounded cleanup before raising `OperationTimeout`. The convenience timeout limits the initial wait. Cleanup can extend the call beyond that time. A cancellation receipt records whether the request was accepted. Check the terminal result and its stop evidence before drawing conclusions about the robot.

## Reconcile a lost reply

If a command raises `SubmissionUnknown`, retain its command ID from `error.details`. Query `robot.commands.get(command_id)` before deciding whether to retry. Once you have an operation ID, `robot.operations.get(operation_id)` can return its retained evidence when permitted by the Agent. A client timeout or lost connection leaves the final outcome uncertain until you retrieve evidence.

See the [API guide](./api-reference.md) for joint groups, framed goals, operation scopes, and guards.
