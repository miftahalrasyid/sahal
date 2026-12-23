from flask_jwt_extended import decode_token
from api.models.user_model import UserRole
from api.services.auth_service import register_user, verify_user_email
from api.services.email_service import generate_verification_token,generate_password_reset_token

LOGIN_URL = "/api/v1/auth/login"
VERIFY_URL = "/api/v1/auth/verify-email"
REFRESH_URL = "/api/v1/auth/refresh"
LOGOUT_URL = "/api/v1/auth/logout"
FORGOT_URL = "/api/v1/auth/forgot-password"
RESET_URL = "/api/v1/auth/reset-password"

def _create_verified_user_and_login(
    client,
    email="miftah@example.com",
    password="StrongPassword123",
    role=UserRole.ADMIN.value,
):
    register_user(email, password, role=role)
    token = generate_verification_token(email)
    verify_user_email(token)

    res = client.post(LOGIN_URL, json={"email": email, "password": password})
    return res.get_json()

def test_unverified_user_cannot_login(client):
    register_user("unverified@example.com", "StrongPassword123")
    res = client.post(
        LOGIN_URL,
        json={"email": "unverified@example.com", "password": "StrongPassword123"},
    )
    assert res.status_code == 403

def test_verify_email_endpoint_success(client):
    register_user("newuser@example.com", "StrongPassword123")
    token = generate_verification_token("newuser@example.com")

    verify_res = client.get(f"{VERIFY_URL}?token={token}")
    assert verify_res.status_code == 200

    login_res = client.post(
        LOGIN_URL,
        json={"email": "newuser@example.com", "password": "StrongPassword123"},
    )
    assert login_res.status_code == 200

def test_verify_email_invalid_token(client):
    res = client.get(f"{VERIFY_URL}?token=invalid-token")
    assert res.status_code == 400

def test_refresh_token_success(client):
    tokens = _create_verified_user_and_login(client)
    refresh_headers = {"Authorization": f"Bearer {tokens['refresh_token']}"}

    res = client.post(REFRESH_URL, headers=refresh_headers)
    data = res.get_json()

    assert res.status_code == 200
    assert "access_token" in data
    assert decode_token(data["access_token"])["role"] == UserRole.ADMIN.value

def test_refresh_rejects_access_token(client):
    tokens = _create_verified_user_and_login(client)
    access_headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    res = client.post(REFRESH_URL, headers=access_headers)
    assert res.status_code == 422

def test_logout_revokes_refresh_token(client):
    tokens = _create_verified_user_and_login(client)
    refresh_headers = {"Authorization": f"Bearer {tokens['refresh_token']}"}

    logout_res = client.post(LOGOUT_URL, headers=refresh_headers)
    assert logout_res.status_code == 200
    assert logout_res.get_json()["message"] == "Successfully logged out."

    reuse_res = client.post(REFRESH_URL, headers=refresh_headers)
    assert reuse_res.status_code == 401

def test_logout_revokes_access_token(client):
    tokens = _create_verified_user_and_login(client)
    access_headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    logout_res = client.post(LOGOUT_URL, headers=access_headers)
    assert logout_res.status_code == 200

    reuse_res = client.post(LOGOUT_URL, headers=access_headers)
    assert reuse_res.status_code == 401

def test_forgot_password_always_returns_200(client):
    # Should return 200 whether the email exists or not (prevents account enumeration)
    res_unknown = client.post(FORGOT_URL, json={"email": "nobody@example.com"})
    assert res_unknown.status_code == 200

def test_reset_password_success_and_login_with_new_password(client):
    _create_verified_user_and_login(client, email="resetme@example.com", password="OldPassword123")
    token = generate_password_reset_token("resetme@example.com")

    reset_res = client.post(RESET_URL, json={
        "token": token,
        "new_password": "NewStrongPassword456",
    })
    assert reset_res.status_code == 200

    # Old password should fail
    old_login = client.post(LOGIN_URL, json={"email": "resetme@example.com", "password": "OldPassword123"})
    assert old_login.status_code == 401

    # New password should succeed
    new_login = client.post(LOGIN_URL, json={"email": "resetme@example.com", "password": "NewStrongPassword456"})
    assert new_login.status_code == 200

def test_reset_password_invalid_token(client):
    res = client.post(RESET_URL, json={
        "token": "bad-token",
        "new_password": "NewStrongPassword456",
    })
    assert res.status_code == 400