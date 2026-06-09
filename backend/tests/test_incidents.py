from datetime import date, timedelta

import pytest
from httpx import AsyncClient

_REGISTER_URL = "/api/v1/auth/register"
_VEHICLES_URL = "/api/v1/vehicles"
_INCIDENTS_URL = "/api/v1/incidents"


async def _auth_header(client: AsyncClient, email: str, company: str = "Inc SRL") -> dict:
    resp = await client.post(
        _REGISTER_URL,
        json={"company_name": company, "full_name": "Admin", "email": email, "password": "password123"},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


async def _create_vehicle(client: AsyncClient, headers: dict) -> str:
    resp = await client.post(
        _VEHICLES_URL,
        json={"plate_number": "B 55 INC", "make": "Dacia", "model": "Logan", "year": 2022},
        headers=headers,
    )
    return resp.json()["id"]


async def _create_incident(client: AsyncClient, headers: dict, vehicle_id: str, **kwargs) -> dict:
    payload = {
        "vehicle_id": vehicle_id,
        "incident_type": "accident",
        "incident_date": date.today().isoformat(),
        "description": "Test incident description",
        **kwargs,
    }
    resp = await client.post(_INCIDENTS_URL, data=payload, headers=headers)
    return resp.json()


async def test_create_incident(client: AsyncClient):
    headers = await _auth_header(client, "cr_inc@test.ro", "Cr Inc SRL")
    vid = await _create_vehicle(client, headers)

    resp = await client.post(
        _INCIDENTS_URL,
        data={
            "vehicle_id": vid,
            "incident_type": "accident",
            "incident_date": date.today().isoformat(),
            "description": "Coliziune ușoară la intersecție",
            "location": "Str. Victoriei nr. 5, București",
            "estimated_cost": "2500.00",
        },
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["incident_type"] == "accident"
    assert data["status"] == "open"
    assert data["estimated_cost"] == 2500.0


async def test_list_incidents(client: AsyncClient):
    headers = await _auth_header(client, "list_inc@test.ro", "List Inc SRL")
    vid = await _create_vehicle(client, headers)

    for itype in ["accident", "breakdown", "theft"]:
        await client.post(
            _INCIDENTS_URL,
            data={"vehicle_id": vid, "incident_type": itype,
                  "incident_date": date.today().isoformat(), "description": f"Test {itype}"},
            headers=headers,
        )

    resp = await client.get(_INCIDENTS_URL, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 3


async def test_filter_by_status(client: AsyncClient):
    headers = await _auth_header(client, "flt_inc@test.ro", "Flt Inc SRL")
    vid = await _create_vehicle(client, headers)

    inc_data = await _create_incident(client, headers, vid)
    inc_id = inc_data["id"]

    # Rezolvăm incidentul
    await client.put(
        f"{_INCIDENTS_URL}/{inc_id}",
        json={"status": "resolved", "resolution_notes": "Reparat la service"},
        headers=headers,
    )
    # Creăm încă unul deschis
    await _create_incident(client, headers, vid)

    open_resp = await client.get(f"{_INCIDENTS_URL}?status=open", headers=headers)
    assert open_resp.json()["total"] == 1

    resolved_resp = await client.get(f"{_INCIDENTS_URL}?status=resolved", headers=headers)
    assert resolved_resp.json()["total"] == 1


async def test_filter_by_vehicle(client: AsyncClient):
    headers = await _auth_header(client, "flt_veh_inc@test.ro", "Flt Veh Inc SRL")
    vid1 = await _create_vehicle(client, headers)
    resp2 = await client.post(
        _VEHICLES_URL,
        json={"plate_number": "IS 1 INC", "make": "Ford", "model": "Transit", "year": 2021},
        headers=headers,
    )
    vid2 = resp2.json()["id"]

    await _create_incident(client, headers, vid1)
    await _create_incident(client, headers, vid1)
    await _create_incident(client, headers, vid2)

    resp = await client.get(f"{_INCIDENTS_URL}?vehicle_id={vid1}", headers=headers)
    assert resp.json()["total"] == 2


async def test_filter_by_date_range(client: AsyncClient):
    headers = await _auth_header(client, "flt_dt_inc@test.ro", "Flt Dt Inc SRL")
    vid = await _create_vehicle(client, headers)

    today = date.today()
    week_ago = (today - timedelta(days=7)).isoformat()
    month_ago = (today - timedelta(days=30)).isoformat()

    await client.post(_INCIDENTS_URL, data={
        "vehicle_id": vid, "incident_type": "breakdown",
        "incident_date": today.isoformat(), "description": "Azi"
    }, headers=headers)
    await client.post(_INCIDENTS_URL, data={
        "vehicle_id": vid, "incident_type": "breakdown",
        "incident_date": month_ago, "description": "Luna trecuta"
    }, headers=headers)

    resp = await client.get(
        f"{_INCIDENTS_URL}?date_from={week_ago}&date_to={today.isoformat()}",
        headers=headers,
    )
    assert resp.json()["total"] == 1


async def test_search_incident(client: AsyncClient):
    headers = await _auth_header(client, "srch_inc@test.ro", "Srch Inc SRL")
    vid = await _create_vehicle(client, headers)

    await _create_incident(client, headers, vid, description="Parbriz spart")
    await _create_incident(client, headers, vid, description="Roata blocata")

    resp = await client.get(f"{_INCIDENTS_URL}?search=parbriz", headers=headers)
    assert resp.json()["total"] == 1


async def test_update_to_resolved(client: AsyncClient):
    headers = await _auth_header(client, "upd_inc@test.ro", "Upd Inc SRL")
    vid = await _create_vehicle(client, headers)
    inc = await _create_incident(client, headers, vid)

    resp = await client.put(
        f"{_INCIDENTS_URL}/{inc['id']}",
        json={
            "status": "resolved",
            "final_cost": 1800.0,
            "resolution_notes": "Reparat complet la service autorizat",
        },
        headers=headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "resolved"
    assert data["final_cost"] == 1800.0


async def test_delete_incident(client: AsyncClient):
    headers = await _auth_header(client, "del_inc@test.ro", "Del Inc SRL")
    vid = await _create_vehicle(client, headers)
    inc = await _create_incident(client, headers, vid)

    resp = await client.delete(f"{_INCIDENTS_URL}/{inc['id']}", headers=headers)
    assert resp.status_code == 204

    list_resp = await client.get(_INCIDENTS_URL, headers=headers)
    assert list_resp.json()["total"] == 0


async def test_cross_tenant_incident(client: AsyncClient):
    headers_a = await _auth_header(client, "ct_ia@test.ro", "CT Inc A")
    headers_b = await _auth_header(client, "ct_ib@test.ro", "CT Inc B")
    vid = await _create_vehicle(client, headers_a)
    inc = await _create_incident(client, headers_a, vid)

    resp = await client.get(f"{_INCIDENTS_URL}/{inc['id']}", headers=headers_b)
    assert resp.status_code == 404


async def test_empty_description_rejected(client: AsyncClient):
    headers = await _auth_header(client, "empty_inc@test.ro", "Empty Inc SRL")
    vid = await _create_vehicle(client, headers)

    resp = await client.post(
        _INCIDENTS_URL,
        data={"vehicle_id": vid, "incident_type": "other",
              "incident_date": date.today().isoformat(), "description": "   "},
        headers=headers,
    )
    assert resp.status_code == 422
