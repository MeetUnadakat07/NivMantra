"""
Unit and integration tests for Authentication endpoints (signup, login, JWT verification).
"""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import uuid
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_auth_signup_and_login():
    unique_str = uuid.uuid4().hex[:8]
    email = f"test.trader.{unique_str}@nivmantra.ai"
    password = "secretpassword123"
    name = "Test Trader"

    # 1. Signup Test
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": name
    }

    res_signup = client.post("/api/v1/auth/signup", json=signup_payload)
    assert res_signup.status_code == 200
    data_signup = res_signup.json()
    assert data_signup["success"] is True
    assert "access_token" in data_signup
    token = data_signup["access_token"]

    # 2. Duplicate Signup should return 400
    res_dup = client.post("/api/v1/auth/signup", json=signup_payload)
    assert res_dup.status_code == 400

    # 3. Login Test
    login_payload = {
        "email": email,
        "password": password
    }
    res_login = client.post("/api/v1/auth/login", json=login_payload)
    assert res_login.status_code == 200
    data_login = res_login.json()
    assert data_login["success"] is True
    assert "access_token" in data_login

    # 4. Get Current User /me Test
    headers = {"Authorization": f"Bearer {token}"}
    res_me = client.get("/api/v1/auth/me", headers=headers)
    assert res_me.status_code == 200
    data_me = res_me.json()
    assert data_me["success"] is True
    assert data_me["user"]["email"] == email
