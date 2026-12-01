---
title: Transport and robot integration
description: Choose a transport and understand what an SDK connection can rely on.
---

## Select a connection and payload transport

`Robot()` tries the default Unix socket before localhost TCP. An explicit URI selects the endpoint. On a capable Agent, the client uses network binary payloads over TCP and shared memory over a Unix socket. Shared memory needs a Linux IPC namespace shared with the Agent. The request protocol stays JSON-RPC.

```python
from ringfour import Robot
from ringfour.enums import Transport

with Robot("ws://127.0.0.1:10101", transport=Transport.NET) as robot:
    if robot.has("cameras"):
        camera = next(iter(robot.cameras.values()))
        print(camera.get_frame().image.shape)
```

`Transport.NET` controls how array payloads are carried. Motion authorization remains an Agent and deployment decision. Use the endpoint and access mode reviewed by the robot integrator.

## Separate mapping from application code

Drivers, ROS topics, controller names, and capability mappings belong in the robot's configuration and profile. Application code can depend on a capability and still need to choose a specific instance or a feature such as depth. Inspect `robot.profile`, `robot.capabilities`, named instances, and actual measurements before treating a configuration as compatible.

Client-side kinematics is an optional dependency group. Use the SDK's kinematics extra when you need the solver, and pass configurations that match the group's current model. A calculation and an admitted robot command are separate steps.
