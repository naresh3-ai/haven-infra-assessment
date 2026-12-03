"""
B2, part 2 — implement the cost-tagging check.

Read fixtures/plan.json for the shape of a `terraform show -json` plan: a `resource_changes`
list, where each entry has a `type`, an `address`, and `change.after`.

Implement check_plan() so it:
  - Looks at every resource whose `change.actions` includes "create" or "update". A replace
    shows up as ["delete", "create"], so it counts. Skip everything else: "no-op", "read" and
    a pure "delete".
  - Only checks resources that can carry tags. An entry is taggable when `change.after` has a
    `tags` key (its value may be null or {}). An entry with no `tags` key, such as a lifecycle
    configuration, is not taggable and must not be flagged.
  - Reads a resource's effective tags from `tags_all` when that key is present, and from `tags`
    otherwise (provider default_tags only show up in `tags_all`).
  - Fails (returns a non-zero exit code) if the effective tags are missing `landlord_account_id`
    or it is blank. That tag identifies the real billing unit, per README.md's domain model —
    not whatever tag the resource happens to already carry.
  - Is idempotent: running this twice against the same plan file produces the same result,
    with no duplicate output and no flipped pass/fail.
  - Prints which specific resource address(es) are missing the tag.

Run manually: python scripts/cost_tag_check.py fixtures/plan.json
"""
import json
import sys
from collections.abc import Mapping
from typing import Any


SUCCESS = 0
POLICY_VIOLATION = 1
INPUT_ERROR = 2


def missing_landlord_account_tags(plan: Mapping[str, Any]) -> list[str]:
    """Return taggable changed resource addresses missing the billing tag."""
    resource_changes = plan.get("resource_changes", [])
    if not isinstance(resource_changes, list):
        raise ValueError("resource_changes must be a list")

    missing: list[str] = []
    seen: set[str] = set()

    for resource in resource_changes:
        if not isinstance(resource, Mapping):
            raise ValueError("each resource change must be an object")

        change = resource.get("change")
        if not isinstance(change, Mapping):
            raise ValueError("each resource change must contain a change object")

        actions = change.get("actions")
        if not isinstance(actions, list):
            raise ValueError("change.actions must be a list")
        if not ({"create", "update"} & set(actions)):
            continue

        after = change.get("after")
        if not isinstance(after, Mapping):
            continue
        if "tags" not in after:
            continue

        effective_tags = after["tags_all"] if "tags_all" in after else after["tags"]
        landlord_account_id = (
            effective_tags.get("landlord_account_id")
            if isinstance(effective_tags, Mapping)
            else None
        )
        if isinstance(landlord_account_id, str) and landlord_account_id.strip():
            continue

        address = resource.get("address")
        if not isinstance(address, str) or not address:
            raise ValueError("each checked resource must have a non-blank address")
        if address not in seen:
            seen.add(address)
            missing.append(address)

    return missing


def check_plan(plan_path: str) -> int:
    """
    Returns an exit code: 0 if every taggable resource being created/changed has a non-blank
    `landlord_account_id`, non-zero otherwise.
    """
    try:
        with open(plan_path, encoding="utf-8") as plan_file:
            plan = json.load(plan_file)
        if not isinstance(plan, Mapping):
            raise ValueError("plan must be a JSON object")
        missing = missing_landlord_account_tags(plan)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Unable to check plan: {error}", file=sys.stderr)
        return INPUT_ERROR

    for address in missing:
        print(address)

    return POLICY_VIOLATION if missing else SUCCESS


if __name__ == "__main__":
    sys.exit(check_plan(sys.argv[1]))
