"""
Write tests here proving:
  1. Happy path: running the check against fixtures/plan.json flags the resources that are
     missing `landlord_account_id` and passes the rest. Work out the right result for every
     entry in the fixture from the rules in scripts/cost_tag_check.py.
  2. Idempotency: running the check twice against the same plan file produces the same
     result both times, with no duplicated output.

Use a test double / your own in-memory plan dict where you don't need a real file on disk —
you don't need to shell out to the real script for every case.
"""
import json
from pathlib import Path

from scripts.cost_tag_check import (
    INPUT_ERROR,
    POLICY_VIOLATION,
    SUCCESS,
    check_plan,
    missing_landlord_account_tags,
)


FIXTURE = Path(__file__).parents[1] / "fixtures" / "plan.json"
EXPECTED_MISSING = [
    "aws_s3_bucket.listing_media",
    "aws_lambda_function.mls_feed_sync",
    "aws_s3_bucket.scratch",
]


def test_fixture_flags_only_taggable_changed_resources_missing_billing_tag(capsys):
    assert check_plan(str(FIXTURE)) == POLICY_VIOLATION
    assert capsys.readouterr().out.splitlines() == EXPECTED_MISSING


def test_check_is_idempotent_for_unchanged_plan(capsys):
    first_result = check_plan(str(FIXTURE))
    first_output = capsys.readouterr()

    second_result = check_plan(str(FIXTURE))
    second_output = capsys.readouterr()

    assert first_result == second_result == POLICY_VIOLATION
    assert first_output == second_output
    assert first_output.out.splitlines() == EXPECTED_MISSING


def test_parser_is_generic_and_uses_effective_tags():
    plan = {
        "resource_changes": [
            _resource("example_widget.first", ["create"], tags={}),
            _resource(
                "example_widget.default_tagged",
                ["update"],
                tags={},
                tags_all={"landlord_account_id": "la-123"},
            ),
            _resource(
                "example_widget.replaced",
                ["delete", "create"],
                tags={"landlord_account_id": "  "},
            ),
            _resource("example_widget.deleted", ["delete"], tags={}),
            _resource("example_widget.not_taggable", ["create"]),
        ]
    }

    assert missing_landlord_account_tags(plan) == [
        "example_widget.first",
        "example_widget.replaced",
    ]


def test_modified_fixture_copy_is_parsed_generically(tmp_path, capsys):
    plan = json.loads(FIXTURE.read_text())
    listing_media = next(
        resource
        for resource in plan["resource_changes"]
        if resource["address"] == "aws_s3_bucket.listing_media"
    )
    listing_media["change"]["after"]["tags"]["landlord_account_id"] = "la-001"
    plan["resource_changes"].append(
        _resource(
            "example_database.new_resource_type",
            ["create"],
            tags={"tenant_id": "ten-999"},
        )
    )
    plan_copy = tmp_path / "modified-plan.json"
    plan_copy.write_text(json.dumps(plan))

    assert check_plan(str(plan_copy)) == POLICY_VIOLATION
    assert capsys.readouterr().out.splitlines() == [
        "aws_lambda_function.mls_feed_sync",
        "aws_s3_bucket.scratch",
        "example_database.new_resource_type",
    ]


def test_duplicate_resource_address_is_reported_once():
    resource = _resource("example_widget.duplicate", ["create"], tags={})
    plan = {"resource_changes": [resource, resource]}

    assert missing_landlord_account_tags(plan) == ["example_widget.duplicate"]


def test_valid_plan_returns_success_without_output(tmp_path, capsys):
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(
        json.dumps(
            {
                "resource_changes": [
                    _resource(
                        "example_widget.valid",
                        ["create"],
                        tags={"landlord_account_id": "la-123"},
                    )
                ]
            }
        )
    )

    assert check_plan(str(plan_path)) == SUCCESS
    assert capsys.readouterr().out == ""


def test_malformed_json_is_an_input_error(tmp_path, capsys):
    plan_path = tmp_path / "plan.json"
    plan_path.write_text("{not-json")

    assert check_plan(str(plan_path)) == INPUT_ERROR
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Unable to check plan:" in captured.err


def _resource(address, actions, *, tags=..., tags_all=...):
    after = {}
    if tags is not ...:
        after["tags"] = tags
    if tags_all is not ...:
        after["tags_all"] = tags_all

    return {
        "address": address,
        "type": "example_widget",
        "change": {"actions": actions, "after": after},
    }
