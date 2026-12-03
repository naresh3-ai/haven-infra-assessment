"""
Write tests here proving:
  1. A PropertyManager scoped to la-001 (pm-001) is DENIED access to la-002's tenant's
     screening report (rep-002).
  2. The same PropertyManager (pm-001) IS allowed access to their own account's screening
     report (rep-001).

Use the `property_managers`, `properties`, `tenants`, and `screening_reports` fixtures from
conftest.py — don't re-invent the seed data here.
"""
from app.access_control import can_access_screening_report
from app.models import Tenant


def test_property_manager_is_denied_report_from_another_landlord_account(
    property_managers, properties, tenants, screening_reports
):
    assert not can_access_screening_report(
        property_managers[0],
        screening_reports[1],
        properties=properties,
        tenants=tenants,
    )


def test_property_manager_is_allowed_report_from_own_landlord_account(
    property_managers, properties, tenants, screening_reports
):
    assert can_access_screening_report(
        property_managers[0],
        screening_reports[0],
        properties=properties,
        tenants=tenants,
    )


def test_access_is_denied_when_tenant_is_missing(
    property_managers, properties, screening_reports
):
    assert not can_access_screening_report(
        property_managers[0],
        screening_reports[0],
        properties=properties,
        tenants=[],
    )


def test_access_is_denied_when_tenant_id_is_ambiguous(
    property_managers, properties, tenants, screening_reports
):
    duplicate = Tenant(
        id=tenants[0].id,
        name="Duplicate tenant",
        property_id=tenants[0].property_id,
    )

    assert not can_access_screening_report(
        property_managers[0],
        screening_reports[0],
        properties=properties,
        tenants=[*tenants, duplicate],
    )
