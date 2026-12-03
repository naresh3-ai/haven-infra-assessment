"""MCP wrapper around Haven's Terraform cost-tag check."""

import json
import os
from pathlib import Path
from typing import Any

from mcp.server import MCPServer

from scripts.cost_tag_check import missing_landlord_account_tags


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MAX_PLAN_BYTES = 10 * 1024 * 1024

mcp = MCPServer("haven-cost-tag-check")


def _plan_root() -> Path:
    return Path(os.environ.get("HAVEN_PLAN_ROOT", PROJECT_ROOT)).resolve()


def _resolve_plan_path(plan_path: str) -> Path:
    root = _plan_root()
    candidate = Path(plan_path)
    if not candidate.is_absolute():
        candidate = root / candidate

    resolved = candidate.resolve(strict=True)
    if not resolved.is_relative_to(root):
        raise ValueError(f"plan path must be inside {root}")
    if not resolved.is_file():
        raise ValueError("plan path must identify a file")
    if resolved.stat().st_size > MAX_PLAN_BYTES:
        raise ValueError(f"plan file exceeds {MAX_PLAN_BYTES} bytes")
    return resolved


@mcp.tool(name="check_plan", structured_output=True)
def check_plan_tool(plan_path: str) -> list[str]:
    """Return resource addresses missing a non-blank landlord_account_id tag."""
    resolved = _resolve_plan_path(plan_path)
    try:
        with resolved.open(encoding="utf-8") as plan_file:
            plan: Any = json.load(plan_file)
    except json.JSONDecodeError as error:
        raise ValueError("plan file is not valid JSON") from error

    if not isinstance(plan, dict):
        raise ValueError("plan must be a JSON object")
    return missing_landlord_account_tags(plan)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
