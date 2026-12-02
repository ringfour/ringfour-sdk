"""Render references from the wheel and check authored Python examples."""

import ast
import importlib
import inspect
import re
from html import escape

from gen_types_reference import build

COMPONENT = "sdk"
MODULES = {
    "ringfour.client": ("Robot", "PowerAPI", "PowerLane"),
    "ringfour.aio.client": ("Robot", "PowerAPI", "PowerLane"),
    "ringfour.sensing": ("Camera", "Lidar", "Arm", "Tool"),
    "ringfour.aio.sensing": ("Camera", "Lidar", "Arm", "Tool"),
    "ringfour.control": ("ControlSession", "SessionOpener"),
    "ringfour.aio.control": ("ControlSession",),
    "ringfour.operations": ("Operation",),
    "ringfour.aio.operations": ("Operation",),
    "ringfour.autonomy": ("SlamAPI", "PlacesAPI"),
    "ringfour.aio.autonomy": ("SlamAPI", "PlacesAPI"),
    "ringfour.guards": ("Guard",),
    "ringfour.aio.guards": ("Guard",),
    "ringfour.commands": ("Commands", "Operations"),
    "ringfour.aio.commands": ("Commands", "Operations"),
    "ringfour.tf": ("TfAPI",),
    "ringfour.aio.tf": ("TfAPI",),
    "ringfour.teleop": ("TeleopSession",),
    "ringfour.aio.teleop": ("TeleopSession",),
    "ringfour.watches": ("WatchHandle",),
    "ringfour.aio.watches": ("WatchHandle",),
    "ringfour.audit": ("AuditAPI",),
    "ringfour.watchers": ("Watches",),
    "ringfour.collision": ("CollisionModel", "CollisionPair"),
    "ringfour.aio.audit": ("AuditAPI",),
}
FUNCTION_MODULES = ("ringfour.kinematics",)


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
    return f"- `{prefix}{name}{params}`"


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


def add_callable(lines: list[str], label: str, member) -> None:
    lines.extend([label, ""])
    add_docstring(lines, member, indent="  ")


def callable_reference() -> str:
    lines = ["""---
title: Python callable reference
description: Public client and capability method signatures and docstrings from the SDK wheel.
---

`ringfour.Robot` is the synchronous entry point. Use `ringfour.aio.Robot`
with `await Robot.connect(...)` for the asynchronous client. Capability
handles normally come from a robot connection. Properties marked below
are accessed without parentheses. See the [API guide](./api-reference.md)
for behavior and requirements. Method entries begin with a brief summary,
followed by details and NumPy-style sections where applicable.
"""]
    for module_name, names in MODULES.items():
        module = importlib.import_module(module_name)
        for name in names:
            cls = getattr(module, name)
            lines.extend([f"## `{module_name}.{name}`", ""])
            add_docstring(lines, cls)
            if module_name == "ringfour.client" and name == "Robot":
                lines.extend([signature("Robot", cls), ""])
            for attr, member in sorted(vars(cls).items()):
                if attr.startswith("_"):
                    continue
                if isinstance(member, property):
                    add_callable(lines, f"- `{attr}` (property)", member.fget)
                elif isinstance(member, (classmethod, staticmethod)):
                    add_callable(lines, signature(attr, member.__func__), member.__func__)
                elif inspect.isfunction(member):
                    add_callable(lines, signature(attr, member), member)
            lines.append("")
    for module_name in FUNCTION_MODULES:
        module = importlib.import_module(module_name)
        lines.extend([f"## `{module_name}`", ""])
        for name, func in sorted(vars(module).items()):
            if not name.startswith("_") and inspect.isfunction(func) and func.__module__ == module_name:
                add_callable(lines, signature(name, func), func)
        lines.append("")
    return "\n".join(lines)


def validate_and_generate(files: dict[str, bytes]) -> dict[str, bytes]:
    check_examples(files)
    return {
        "callable-reference.md": callable_reference().encode(),
        "types-reference.md": build(include_profile=False).encode(),
    }
