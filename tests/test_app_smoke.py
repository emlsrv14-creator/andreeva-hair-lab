from contextlib import asynccontextmanager
import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture
def client(monkeypatch):
    # Exercise HTTP routes without starting Telegram polling or mutating a real DB.
    @asynccontextmanager
    async def no_lifespan(app):
        yield

    monkeypatch.setattr(main.app.router, "lifespan_context", no_lifespan)
    with TestClient(main.app) as test_client:
        yield test_client


def test_health_and_database_health_routes(client, monkeypatch):
    monkeypatch.setattr(main, "DATABASE_URL", None)

    assert client.get("/health").status_code == 200
    assert client.get("/health").json() == {"status": "ok"}
    response = client.get("/db-health")
    assert response.status_code == 503
    assert response.json() == {"status": "database_url_missing"}


def test_client_and_admin_pages_are_served(client):
    client_page = client.get("/")
    admin_page = client.get("/admin")

    assert client_page.status_code == 200
    assert "text/html" in client_page.headers["content-type"]
    assert 'id="bookingCalendar"' in client_page.text
    assert 'id="bookingSlots"' in client_page.text
    assert 'id="bookingServices"' in client_page.text

    assert admin_page.status_code == 200
    assert "text/html" in admin_page.headers["content-type"]
    assert 'id="appointmentModal"' in admin_page.text
    assert "/api/admin/appointments/get" in admin_page.text
    assert "/api/admin/requests/list" in admin_page.text


def test_public_booking_services_route_returns_duration_and_price(client, monkeypatch):
    services = [{
        "code": "keratin",
        "name": "Кератин",
        "duration_minutes": 210,
        "pricing_type": "hair",
        "pricing": {"length_tiers": [{"max": 35, "min_price": 2500, "max_price": 3000}]},
    }]
    monkeypatch.setattr(main, "list_services", lambda active_only=False: services)

    response = client.get("/api/booking/services")

    assert response.status_code == 200
    assert response.json()["services"][0]["duration_minutes"] == 210
    assert response.json()["services"][0]["pricing"]["length_tiers"][0]["min_price"] == 2500


def test_booking_dates_and_slots_routes_use_requested_duration(client, monkeypatch):
    calls = {}
    monkeypatch.setattr(
        main, "get_available_dates",
        lambda start, end, duration: calls.update(dates=(start, end, duration)) or ["2026-12-22"],
    )
    monkeypatch.setattr(
        main, "get_available_slots",
        lambda day, duration: calls.update(slots=(day, duration)) or [{"id": 7, "duration_minutes": 210}],
    )

    dates = client.get(
        "/api/booking/dates",
        params={"start_date": "2026-12-01", "end_date": "2026-12-31", "min_duration_minutes": 210},
    )
    slots = client.get(
        "/api/booking/slots/2026-12-22",
        params={"min_duration_minutes": 210},
    )

    assert dates.status_code == 200
    assert dates.json() == {"dates": ["2026-12-22"]}
    assert calls["dates"] == (
        __import__("datetime").date(2026, 12, 1),
        __import__("datetime").date(2026, 12, 31),
        210,
    )
    assert slots.status_code == 200
    assert slots.json()["slots"][0]["duration_minutes"] == 210
    assert calls["slots"] == (__import__("datetime").date(2026, 12, 22), 210)


def make_telegram_init_data(user):
    values = {
        "auth_date": str(int(time.time())),
        "query_id": "test-query",
        "user": json.dumps(user, separators=(",", ":")),
    }
    data_check_string = "\\n".join(
        f"{key}={value}" for key, value in sorted(values.items())
    )
    secret_key = hmac.new(
        main.BOT_TOKEN.encode(), b"WebAppData", hashlib.sha256
    ).digest()
    values["hash"] = hmac.new(
        secret_key, data_check_string.encode(), hashlib.sha256
    ).hexdigest()
    return urlencode(values)


def test_telegram_init_data_signature_is_verified():
    user = {"id": 123456789, "first_name": "Test Client", "username": "test_client"}
    init_data = make_telegram_init_data(user)

    assert main.verify_telegram_data(init_data) == user


def test_telegram_init_data_rejects_tampered_signature():
    from fastapi import HTTPException

    init_data = make_telegram_init_data({"id": 123456789, "first_name": "Test"})
    with pytest.raises(HTTPException) as error:
        main.verify_telegram_data(init_data + "x")
    assert error.value.status_code == 401


def test_client_booking_endpoint_passes_telegram_identity_and_services(client, monkeypatch):
    captured = {}
    monkeypatch.setattr(
        main, "create_appointment",
        lambda **kwargs: captured.update(kwargs) or {"success": True, "appointment_id": 42},
    )
    monkeypatch.setattr(main, "bot", None)

    user = {"id": 123456789, "first_name": "Test Client", "username": "test_client"}
    response = client.post("/api/booking/create", json={
        "init_data": make_telegram_init_data(user),
        "slot_id": 7,
        "services": [{"service_code": "keratin", "hair_length": 45, "hair_thickness": 10}],
    })

    assert response.status_code == 200
    assert response.json() == {"success": True, "appointment_id": 42}
    assert captured["telegram_id"] == 123456789
    assert captured["client_name"] == "Test Client"
    assert captured["username"] == "test_client"
    assert captured["slot_id"] == 7
    assert captured["services"][0]["service_code"] == "keratin"


def test_admin_services_endpoint_requires_admin_and_returns_catalog(client, monkeypatch):
    service = {"code": "spa", "name": "SPA-уход", "duration_minutes": 90}
    monkeypatch.setattr(main, "require_admin", lambda init_data: {"id": 123456789})
    monkeypatch.setattr(main, "list_services", lambda active_only=False: [service])

    response = client.post(
        "/api/admin/services/list",
        json={"init_data": "signed-admin-test-data"},
    )

    assert response.status_code == 200
    assert response.json() == {"services": [service]}


def test_admin_services_endpoint_rejects_non_admin(client, monkeypatch):
    from fastapi import HTTPException

    def reject(_):
        raise HTTPException(status_code=403, detail="Access denied")

    # The route must not expose the admin catalog when authorization fails.
    monkeypatch.setattr(main, "require_admin", reject)
    response = client.post(
        "/api/admin/services/list",
        json={"init_data": "not-an-admin"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Access denied"
