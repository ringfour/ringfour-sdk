---
title: Read data from a robot
description: Read named camera streams, interpret measurement freshness, and use robot frames.
---

## Read a color frame

Choose the camera by its profile name. This example uses `base`.

```python
from ringfour import Robot

with Robot("ws://127.0.0.1:10101") as robot:
    camera = robot.cameras["base"]
    frame = camera.get_frame()
    pixels = frame.image.copy()
    print(pixels.shape)
```

The frame holds the captured NumPy array and its metadata. Copy it if you need writable bytes. For a profile that provides both color and depth, `get_synced()` returns the paired image and depth frames. Use that capture with `deproject()` when relating an image pixel to another robot frame. A capture handle has a finite lifetime.

## Read a measured pose

```python
from ringfour import Robot

with Robot("ws://127.0.0.1:10101") as robot:
    if robot.has("mobility"):
        observed = robot.get_pose_measurement(
            frame="@odom", max_age=0.5, timeout=1.0, require_valid=False
        )
        print(observed)
```

`max_age` is a freshness budget in seconds. `timeout` is how long the request waits. With `require_valid=False`, the measurement envelope lets you inspect unavailable or stale feedback. Use `get_pose()` when your code needs a valid value. It raises a typed error when the requested feedback cannot be used.

Use the frame that matches the job. `@base` refers to the robot body, `@odom` follows local odometry, and `@map` depends on the robot's map transform. Availability comes from the running ROS stack and profile. Checking an advertised capability tells you what the Agent exposes. It can still report unavailable data at runtime.
