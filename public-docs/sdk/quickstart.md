---
title: Connect to a robot
description: Install the Python SDK, connect to an existing Agent, and discover the capabilities it exposes.
---

## Install the SDK

Use Python 3.10 or later. Download the wheel matching this documentation's version from [SDK releases](https://github.com/ringfour/ringfour-sdk/releases). Run the following in a virtual environment from the directory with the matching wheel.

```sh
python -m pip install ./ringfour_sdk-*.whl
```

The distribution is named `ringfour-sdk`. In Python, import `ringfour`.

## Discover what the robot exposes

Use an endpoint provided by the robot integrator. The example uses a local Agent on port 10101. The context manager closes the connection when the block ends.

```python
from ringfour import Robot

with Robot("ws://127.0.0.1:10101") as robot:
    print(robot.name, robot.profile.model)
    print(sorted(robot.capabilities))
    if robot.has("cameras"):
        print(list(robot.cameras))
    if robot.has("groups"):
        print(list(robot.groups))
```

A profile determines the advertised capabilities and instance names. Use `robot.cameras[name]` or `robot.groups[name]` when you know which instance the job needs. The singular `robot.camera` and `robot.arm` require exactly one applicable instance. Accessing a capability the robot does not advertise can raise `CapabilityNotSupported`.

## Connect from async Python

```python
import asyncio
from ringfour.aio import Robot

async def main():
    async with await Robot.connect("ws://127.0.0.1:10101") as robot:
        print(robot.name, sorted(robot.capabilities))

asyncio.run(main())
```

Use the sync client in regular Python code. Use the async client when it needs to share your application's event loop. Remote async methods are awaited. Local metadata and capability properties can be read directly.
