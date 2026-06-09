from datetime import date, timedelta

import pytest
from httpx import AsyncClient

_REGISTER_URL = "/api/v1/auth/register"
_VEHICLES_URL = "/api/v1/vehicles"
_DRIVERS_URL = "/api/v1/drivers"
_DOCS_URL = "/api/v1/documents"
_NOTIFS_URL = "/api/v1/notifications"


async def _auth_header(client: AsyncClient, email: str, company: str = "Doc SRL") -> dict:
    resp = await client.post(
        _REGISTER_URL,
        json={"company_name": company, "full_name": "Admin", "email": email, "password": "password123"},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


async def _create_vehicle(client: AsyncClient, headers: dict) -> str:
    resp = await client.post(
        _VEHICLES_URL,
        json={"plate_number": "B 11 DOC", "make": "Dacia", "model": "Logan", "year": 2022},
        headers=headers,
    )
    return resp.json()["id"]


async def test_create_document_for_vehicle(client: AsyncClient):
    headers = await _auth_header(client, "doc_v@test.ro", "DocV SRL")
    vehicle_id = await _create_vehicle(client, headers)
    expiry = (date.today() + timedelta(days=90)).isoformat()

    resp = await client.post(
        _DOCS_URL,
        data={
            "doc_type": "itp",
            "entity_type": "vehicle",
            "vehicle_id": vehicle_id,
            "expiry_date": expiry,
        },
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["doc_type"] == "itp"
    assert data["expiry_status"] == "ok"


async def test_document_expiring_soon(client: AsyncClient):
    headers = await _auth_header(client, "doc_es@test.ro", "DocES SRL")
    vehicle_id = await _create_vehicle(client, headers)
    expiry = (date.today() + timedelta(days=10)).isoformat()

    resp = await client.post(
        _DOCS_URL,
        data={
            "doc_type": "rca",
            "entity_type": "vehicle",
            "vehicle_id": vehicle_id,
            "expiry_date": expiry,
        },
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["expiry_status"] == "expiring_soon"


async def test_document_expired(client: AsyncClient):
    headers = await _auth_header(client, "doc_exp@test.ro", "DocExp SRL")
    vehicle_id = await _create_vehicle(client, headers)
    expiry = (date.today() - timedelta(days=5)).isoformat()

    resp = await client.post(
        _DOCS_URL,
        data={
            "doc_type": "casco",
            "entity_type": "vehicle",
            "vehicle_id": vehicle_id,
            "expiry_date": expiry,
        },
        headers=headers,
    )
    assert resp.status_code == 201
    assert resp.json()["expiry_status"] == "expired"


async def test_list_documents_by_vehicle(client: AsyncClient):
    headers = await _auth_header(client, "list_doc@test.ro", "ListDoc SRL")
    vehicle_id = await _create_vehicle(client, headers)

    for doc_type in ["itp", "rca"]:
        await client.post(
            _DOCS_URL,
            data={"doc_type": doc_type, "entity_type": "vehicle", "vehicle_id": vehicle_id},
            headers=headers,
        )

    resp = await client.get(f"{_DOCS_URL}?vehicle_id={vehicle_id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 2


async def test_delete_document(client: AsyncClient):
    headers = await _auth_header(client, "del_doc@test.ro", "DelDoc SRL")
    vehicle_id = await _create_vehicle(client, headers)

    create_resp = await client.post(
        _DOCS_URL,
        data={"doc_type": "itp", "entity_type": "vehicle", "vehicle_id": vehicle_id},
        headers=headers,
    )
    doc_id = create_resp.json()["id"]

    resp = await client.delete(f"{_DOCS_URL}/{doc_id}", headers=headers)
    assert resp.status_code == 204

    list_resp = await client.get(f"{_DOCS_URL}?vehicle_id={vehicle_id}", headers=headers)
    assert list_resp.json()["total"] == 0


async def test_cross_tenant_document_access(client: AsyncClient):
    headers_a = await _auth_header(client, "ct_doc_a@test.ro", "CT Doc A")
    headers_b = await _auth_header(client, "ct_doc_b@test.ro", "CT Doc B")

    vehicle_id = await _create_vehicle(client, headers_a)
    create_resp = await client.post(
        _DOCS_URL,
        data={"doc_type": "itp", "entity_type": "vehicle", "vehicle_id": vehicle_id},
        headers=headers_a,
    )
    doc_id = create_resp.json()["id"]

    # Compania B nu trebuie să vadă documentul
    resp = await client.get(f"{_DOCS_URL}?vehicle_id={vehicle_id}", headers=headers_b)
    assert resp.json()["total"] == 0


async def test_notifications_empty_on_start(client: AsyncClient):
    headers = await _auth_header(client, "notif_emp@test.ro", "NotifEmp SRL")
    resp = await client.get(_NOTIFS_URL, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 0
    assert resp.json()["unread_count"] == 0
