from datetime import date, timedelta

import pytest
from httpx import AsyncClient

_REGISTER_URL = "/api/v1/auth/register"
_VEHICLES_URL = "/api/v1/vehicles"
_DOCS_URL = "/api/v1/documents"
_INCIDENTS_URL = "/api/v1/incidents"
_FUEL_URL = lambda vid: f"/api/v1/vehicles/{vid}/fuel"
_STATS_URL = "/api/v1/dashboard/stats"


async def _auth_header(client: AsyncClient, email: str, company: str = "Dash SRL") -> dict:
    resp = await client.post(
        _REGISTER_URL,
        json={"company_name": company, "full_name": "Admin", "email": email, "password": "password123"},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


async def _create_vehicle(client: AsyncClient, headers: dict, plate: str = "B 00 DAS") -> str:
    resp = await client.post(
        _VEHICLES_URL,
        json={"plate_number": plate, "make": "Dacia", "model": "Logan", "year": 2022},
        headers=headers,
    )
    return resp.json()["id"]


async def test_dashboard_stats_empty(client: AsyncClient):
    headers = await _auth_header(client, "dash_empty@test.ro", "Dash Empty SRL")
    resp = await client.get(_STATS_URL, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["vehicles"]["total"] == 0
    assert data["incidents"]["open"] == 0
    assert data["documents"]["expired"] == 0


async def test_dashboard_stats_with_data(client: AsyncClient):
    headers = await _auth_header(client, "dash_data@test.ro", "Dash Data SRL")
    vid = await _create_vehicle(client, headers)

    # Adăugăm document expirat
    await client.post(
        _DOCS_URL,
        data={
            "doc_type": "itp",
            "entity_type": "vehicle",
            "vehicle_id": vid,
            "expiry_date": (date.today() - timedelta(days=5)).isoformat(),
        },
        headers=headers,
    )

    # Adăugăm incident deschis
    await client.post(
        _INCIDENTS_URL,
        data={
            "vehicle_id": vid,
            "incident_type": "breakdown",
            "incident_date": date.today().isoformat(),
            "description": "Test incident",
        },
        headers=headers,
    )

    # Adăugăm alimentare
    await client.post(
        _FUEL_URL(vid),
        json={
            "entry_date": date.today().isoformat(),
            "liters": 50.0,
            "cost_per_liter": 7.5,
            "km_at_entry": 10000,
        },
        headers=headers,
    )

    resp = await client.get(_STATS_URL, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["vehicles"]["total"] == 1
    assert data["vehicles"]["active"] == 1
    assert data["documents"]["expired"] == 1
    assert data["incidents"]["open"] == 1
    assert data["costs"]["fuel_this_month"] == round(50.0 * 7.5, 2)
    assert len(data["monthly_costs"]) == 6


async def test_vehicle_pdf_report(client: AsyncClient):
    headers = await _auth_header(client, "pdf_v@test.ro", "PDF V SRL")
    vid = await _create_vehicle(client, headers, "PDF01")

    resp = await client.get(f"/api/v1/reports/vehicles/{vid}/pdf", headers=headers)
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert len(resp.content) > 1000  # PDF real, nu gol


async def test_fleet_pdf_report(client: AsyncClient):
    headers = await _auth_header(client, "pdf_f@test.ro", "PDF F SRL")
    await _create_vehicle(client, headers, "FL01")
    await _create_vehicle(client, headers, "FL02")

    resp = await client.get("/api/v1/reports/fleet/pdf", headers=headers)
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"


async def test_fuel_csv_export(client: AsyncClient):
    headers = await _auth_header(client, "csv_f@test.ro", "CSV F SRL")
    vid = await _create_vehicle(client, headers, "CSV01")

    for km in [10000, 10500]:
        await client.post(
            _FUEL_URL(vid),
            json={
                "entry_date": date.today().isoformat(),
                "liters": 40.0,
                "cost_per_liter": 7.0,
                "km_at_entry": km,
            },
            headers=headers,
        )

    resp = await client.get(f"/api/v1/reports/vehicles/{vid}/fuel/csv", headers=headers)
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]
    lines = resp.text.strip().split("\n")
    assert len(lines) == 3  # header + 2 rânduri


async def test_cross_tenant_pdf(client: AsyncClient):
    headers_a = await _auth_header(client, "ct_pdf_a@test.ro", "CT PDF A")
    headers_b = await _auth_header(client, "ct_pdf_b@test.ro", "CT PDF B")
    vid = await _create_vehicle(client, headers_a, "CTX01")

    resp = await client.get(f"/api/v1/reports/vehicles/{vid}/pdf", headers=headers_b)
    assert resp.status_code == 404
