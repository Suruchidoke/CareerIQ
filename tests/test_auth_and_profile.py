def test_register_login_logout_flow(client):
    # Register
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "alex@example.com",
            "full_name": "Alex Rivera",
            "password": "SecurePass2026!",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["user"]["email"] == "alex@example.com"
    assert data["user"]["is_demo"] is False
    token = data["access_token"]

    # Duplicate email blocked
    dup = client.post(
        "/api/auth/register",
        json={
            "email": "alex@example.com",
            "full_name": "Alex Duplicate",
            "password": "SecurePass2026!",
        },
    )
    assert dup.status_code == 409

    # Wrong password rejected
    bad_login = client.post(
        "/api/auth/login",
        json={"email": "alex@example.com", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # Me works with token
    headers = {"Authorization": f"Bearer {token}"}
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["full_name"] == "Alex Rivera"

    # Logout revokes token
    out = client.post("/api/auth/logout", headers=headers)
    assert out.status_code == 200

    after_logout = client.get("/api/auth/me", headers=headers)
    assert after_logout.status_code == 401


def test_profile_update_normalizes_skills_and_deletion(client, registered_headers):
    update_res = client.put(
        "/api/profile",
        headers=registered_headers,
        json={
            "headline": "CS Senior",
            "education_level": "B.S. Computer Science",
            "target_role": "Data Analyst",
            "self_reported_skills": ["python programming", "ml", "postgres"],
            "interests": ["Analytics"],
            "career_goals": "Become a Data Analyst",
            "location": "Remote",
        },
    )
    assert update_res.status_code == 200
    body = update_res.json()
    assert "Python" in body["self_reported_skills"]
    assert "Machine Learning" in body["self_reported_skills"]
    assert "PostgreSQL" in body["self_reported_skills"]
    assert body["completion_pct"] >= 80

    # Delete account permanently
    del_res = client.delete("/api/profile/account", headers=registered_headers)
    assert del_res.status_code == 200

    me_after = client.get("/api/auth/me", headers=registered_headers)
    assert me_after.status_code == 401
