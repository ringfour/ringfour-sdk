"""Render references from the wheel and check authored Python examples."""

import ast
import importlib
import inspect
import json
import re
from html import escape

from gen_types_reference import build

COMPONENT = "sdk"
TOPICS = {
    "robot": ("Robot client", {"ringfour.client": ("Robot",)}),
    "async-robot": ("Async robot client", {"ringfour.aio.client": ("Robot",)}),
    "sensing": ("Cameras and lidar", {
        "ringfour.sensing": ("Camera", "Lidar"),
        "ringfour.aio.sensing": ("Camera", "Lidar"),
    }),
    "joints-and-tools": ("Joints and tools", {
        "ringfour.sensing": ("Arm", "Tool"),
        "ringfour.aio.sensing": ("Arm", "Tool"),
    }),
    "control": ("Control, power, and teleoperation", {
        "ringfour.control": ("ControlSession", "SessionOpener"),
        "ringfour.aio.control": ("ControlSession",),
        "ringfour.client": ("PowerAPI", "PowerLane"),
        "ringfour.aio.client": ("PowerAPI", "PowerLane"),
        "ringfour.teleop": ("TeleopSession",),
        "ringfour.aio.teleop": ("TeleopSession",),
    }),
    "operations": ("Operations and commands", {
        "ringfour.operations": ("Operation",),
        "ringfour.aio.operations": ("Operation",),
        "ringfour.commands": ("Commands", "Operations"),
        "ringfour.aio.commands": ("Commands", "Operations"),
    }),
    "mapping": ("Mapping, places, and transforms", {
        "ringfour.autonomy": ("SlamAPI", "PlacesAPI"),
        "ringfour.aio.autonomy": ("SlamAPI", "PlacesAPI"),
        "ringfour.tf": ("TfAPI",),
        "ringfour.aio.tf": ("TfAPI",),
    }),
    "monitoring": ("Guards, watches, and audit", {
        "ringfour.guards": ("Guard",),
        "ringfour.aio.guards": ("Guard",),
        "ringfour.watches": ("WatchHandle",),
        "ringfour.aio.watches": ("WatchHandle",),
        "ringfour.watchers": ("Watches",),
        "ringfour.audit": ("AuditAPI",),
        "ringfour.aio.audit": ("AuditAPI",),
    }),
    "kinematics": ("Kinematics and collision models", {
        "ringfour.kinematics": (),
        "ringfour.collision": ("CollisionModel", "CollisionPair"),
    }),
}


def check_examples(files: dict[str, bytes]) -> None:
    for name, body in files.items():
        if not name.endswith(".md"):
            continue
        for snippet in re.findall(r"^\x60{3}python\n(.*?)^\x60{3}$", body.decode(), re.M | re.S):
            compile(snippet, name, "exec")
            for node in ast.walk(ast.parse(snippet)):
                if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "ringfour":
                    module = importlib.import_module(node.module)
                    for item in node.names:
                        if not hasattr(module, item.name):
                            importlib.import_module(f"{node.module}.{item.name}")


def signature(name: str, member) -> str:
    params = inspect.signature(member)
    params = params.replace(parameters=[p for p in params.parameters.values() if p.name not in {"self", "cls"}])
    prefix = "async " if inspect.iscoroutinefunction(member) or inspect.isasyncgenfunction(member) else ""
    return f"{prefix}{name}{params}"


DOC_SECTIONS = {"Parameters", "Returns", "Raises", "Yields", "Notes", "Examples", "See Also"}
GOOGLE_SECTIONS = {"Args:": "Parameters", "Returns:": "Returns", "Raises:": "Raises", "Yields:": "Yields"}


def markdown_text(text: str) -> str:
    return escape(text, quote=False).replace("{", "&#123;").replace("}", "&#125;")


def add_docstring(lines: list[str], member, *, indent: str = "") -> None:
    doc = inspect.getdoc(member)
    if not doc:
        return

    numpy_sections = "|".join(sorted(DOC_SECTIONS))
    parts = re.split(rf"(?m)^({numpy_sections})\n-{{3,}}$", doc)
    for index, part in enumerate(parts):
        if index % 2:
            lines.extend([f"{indent}**{part}**", ""])
            continue
        for line in part.strip("\n").splitlines():
            if line in GOOGLE_SECTIONS:
                lines.extend(["", f"{indent}**{GOOGLE_SECTIONS[line]}**", ""])
            elif index and parts[index - 1] in {"Parameters", "Returns", "Raises", "Yields", "See Also"} and line and not line[0].isspace():
                lines.extend(["", f"{indent}**{markdown_text(line)}**", ""])
            else:
                lines.append(indent + markdown_text(line.strip()) if line.strip() else "")
        lines.append("")


def add_callable(lines: list[str], name: str, member, *, property: bool = False) -> None:
    lines.extend([f"### `{name}`", ""])
    if property:
        lines.extend(["Property. Access it without parentheses.", ""])
    else:
        lines.extend(["```python", signature(name, member), "```", ""])
    add_docstring(lines, member)


def topic_page(title: str, modules: dict[str, tuple[str, ...]]) -> str:
    lines = [
        "---", f"title: {title}",
        f"description: Python SDK signatures and docstrings for {title.lower()}.",
        "---", "",
        "[Browse the callable reference](./index.md)", "",
    ]
    for module_name, names in modules.items():
        module = importlib.import_module(module_name)
        if not names:
            lines.extend([f"## `{module_name}`", ""])
            for name, func in sorted(vars(module).items()):
                if not name.startswith("_") and inspect.isfunction(func) and func.__module__ == module_name:
                    add_callable(lines, name, func)
        for name in names:
            cls = getattr(module, name)
            lines.extend([f"## `{module_name}.{name}`", ""])
            add_docstring(lines, cls)
            if module_name == "ringfour.client" and name == "Robot":
                lines.extend(["```python", signature("Robot", cls), "```", ""])
            for attr, member in sorted(vars(cls).items()):
                if attr.startswith("_"):
                    continue
                if isinstance(member, property):
                    add_callable(lines, attr, member.fget, property=True)
                elif isinstance(member, (classmethod, staticmethod)):
                    add_callable(lines, attr, member.__func__)
                elif inspect.isfunction(member):
                    add_callable(lines, attr, member)
    return "\n".join(lines)


def callable_pages() -> dict[str, bytes]:
    directory = "callable-reference"
    index = ["""---
title: Python callable reference
description: Browse Python SDK signatures and docstrings by topic.
---

Use `ringfour.Robot` in synchronous code and `await ringfour.aio.Robot.connect(...)`
in asynchronous code. Capability handles come from a robot connection.
See the [API guide](../api-reference.md) for behavior and requirements.

## Browse by topic
"""]
    files = {}
    anchors = []
    for slug, (title, modules) in TOPICS.items():
        index.append(f"- [{title}](./{slug}.md)")
        files[f"{directory}/{slug}.md"] = topic_page(title, modules).encode()
        # Keep headings from the former single-page reference as link targets.
        for module, names in modules.items():
            for symbol in (f"{module}.{name}" for name in names) if names else (module,):
                anchors.extend([f"### `{symbol}`", "", f"[Open {title}](./{slug}.md)", ""])
    index.extend(["", "## Browse by symbol", "", *anchors])
    files[f"{directory}/index.md"] = "\n".join(index).encode()
    files[f"{directory}/meta.json"] = json.dumps({
        "title": "Python callable reference",
        "pages": ["index", *TOPICS],
    }, indent=2).encode() + b"\n"
    return files


def validate_and_generate(files: dict[str, bytes]) -> dict[str, bytes]:
    check_examples(files)
    return {
        **callable_pages(),
        "types-reference.md": build(include_profile=False).encode(),
    }
