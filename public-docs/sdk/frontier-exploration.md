---
title: Find frontiers in an occupancy grid
description: Use NumPy and SciPy to find the edge between known free space and unmapped cells.
---

When a robot maps a room, the map grows one observation at a time. A frontier is a known free cell next to an unknown cell. Finding these edges gives your App a set of places to consider for its next observation.

## Find the edge on a small map

Install SciPy in the Python environment that contains the SDK. Run this example without a robot:

```python
import numpy as np
from scipy.ndimage import binary_dilation, generate_binary_structure


def frontier_cells(grid):
    """Return frontier coordinates as (row, column) pairs."""
    unknown = grid == -1
    free = grid == 0
    neighbors = generate_binary_structure(rank=2, connectivity=1)
    adjacent_to_unknown = binary_dilation(unknown, structure=neighbors)
    return np.argwhere(free & adjacent_to_unknown)


grid = np.array([
    [ 0, 0, -1, -1],
    [ 0, 0,  0, -1],
    [ 0, 100, 0, -1],
], dtype=np.int8)

print(frontier_cells(grid).tolist())
```

NumPy splits the map into free and unknown cells. SciPy expands the unknown mask by one cell along each edge. Intersect that mask with the free cells to keep the known side of the frontier. The example prints `[[0, 1], [1, 2], [2, 2]]`. Change `connectivity` to `2` and compare the result when diagonal neighbors count too.

## Read the map from a robot

Use an Agent with the `slam` capability and a running ROS 2 mapping stack that publishes an occupancy grid. Set `RINGFOUR_AGENT_URL` to the endpoint from your integrator. In the example above, replace the array and final print with:

```python
import os

from ringfour import Robot

with Robot(os.environ["RINGFOUR_AGENT_URL"]) as robot:
    grid = robot.get_map()
    print(frontier_cells(grid.to_numpy()).tolist())
```

`get_map()` returns an `OccupancyGrid` with a cell size in metres, an origin pose, and a NumPy array indexed by row and column. The loop between mapping and [navigation](./api-reference.md#accepted-finite-operations) needs one more step. Choose a reachable viewpoint, convert it into a goal in the map frame using the grid origin and resolution, and let the robot's navigation stack plan from its current pose. Read the grid again after arriving. Frontier cells alone give you no evidence of route clearance or reachability.

## Choose what to change

- **Frontier definition.** Start with four neighbors that share an edge. Try eight neighbors to see how diagonal contact changes the candidates.
- **Viewpoint selection.** Use a known free area with clearance from obstacles and a view of the frontier. The frontier cell itself is only a map observation.
- **Goal ranking.** Compare how much unknown space a viewpoint can reveal with the estimated travel cost. Try favoring nearby viewpoints before increasing the value of unexplored area.

The array example was checked with SDK 1.0.0 (commit `f080aee`) and SciPy 1.18.1. Reading a live map and selecting, reaching, and reviewing a goal still need a simulator check.
