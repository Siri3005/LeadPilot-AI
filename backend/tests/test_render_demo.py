import os
import secrets

import pytest
from fastapi.testclient import TestClient
from render_demo import build_demo


def test_render_sandbox(monkeypatch, tmp_path):
    monkeypatch.setattr(os, "environ", {"RENDER_EXTERNAL_HOSTNAME": "test.onrender.com"})
    secret = tmp_path / "demo-passphrase"
    password = secrets.token_urlsafe(32)
    secret.write_text(password)
    origin = "https://test.onrender.com"
    with TestClient(build_demo(secret), base_url=origin, headers={"Origin": origin}) as client:
        assert client.get("/healthz").json() == {"ok": True}
        assert client.get("/healthz", headers={"Host": "other.onrender.com"}).status_code == 403
        assert client.get("/console/workspace").status_code == 401
        body = {"password": password}
        login = "/console/login"
        assert client.post(login, json=body, headers={"Origin": "http://test.onrender.com"}).status_code == 403
        assert client.post(login, json={"password": "x" * 17000}).status_code == 413
        response = client.post(login, json=body)
        assert response.status_code == 200
        cookie = response.headers["set-cookie"].lower()
        assert all(flag in cookie for flag in ["secure", "httponly", "samesite=strict"])
        data = client.get("/console/workspace").json()
        assert data["system"]["mode"] == "Demo Sandbox"
        assert not data["system"]["gemini"]
        assert data["system"]["calendar"] == data["system"]["delivery"] == "simulated"
        assert len(data["leads"]) == 20
        assert len(client.get("/console/evaluation").json()["cases"]) == 60
        operator = client.cookies.get("__Secure-pilot")
        client.cookies.clear()
        assert client.post("/console/demo", json={}, headers={"Origin": "https://other.onrender.com"}).status_code == 403
        assert client.post("/console/demo", json={}).is_success
        assert client.post("/console/demo", json={}).status_code == 409
        guest = client.cookies.get("__Secure-pilot")
        assert guest and guest != operator
        body = {"sender_id": "visitor", "message_id": "one", "email": "visitor@example.invalid", "text": "Need a CRM"}
        assert client.post("/console/api/webhooks/instagram", json=body).is_success
        assert len(client.get("/console/workspace").json()["leads"]) == 21
        client.cookies.clear()
        assert client.post("/console/demo", json={}).is_success
        assert len(client.get("/console/workspace").json()["leads"]) == 20
        assert client.post("/console/logout", json={}).is_success
        client.cookies.set("__Secure-pilot", operator, domain="test.onrender.com", path="/console")
        assert len(client.get("/console/workspace").json()["leads"]) == 20
        assert client.post("/console/logout", json={}).is_success
        assert client.get("/console/workspace").status_code == 401


@pytest.mark.parametrize("key", ["DATABASE_URL", "GEMINI_API_KEY", "GOOGLE_API_KEY"])
def test_refuse_provider_credentials(monkeypatch, key):
    monkeypatch.setenv(key, "unexpected")
    with pytest.raises(RuntimeError, match="Remove provider credentials"):
        build_demo()
