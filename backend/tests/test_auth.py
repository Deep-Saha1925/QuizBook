def test_register_login_and_me(client, make_teacher):
    headers = make_teacher("teacher@example.com")
    r = client.get("/auth/me", headers=headers)
    assert r.status_code == 200
    assert r.json()["email"] == "teacher@example.com"


def test_duplicate_email_is_rejected_and_password_never_returned(client):
    body = {"email": "dup@example.com", "password": "password123"}
    first = client.post("/auth/register", json=body)
    assert first.status_code == 201
    assert "password" not in first.text

    second = client.post("/auth/register", json=body)
    assert second.status_code == 409


def test_wrong_password_and_missing_token_are_rejected(client, make_teacher):
    make_teacher("teacher@example.com")
    bad = client.post(
        "/auth/login", data={"username": "teacher@example.com", "password": "wrong-password"}
    )
    assert bad.status_code == 401
    assert client.get("/auth/me").status_code == 401

def test_login_is_blocked_after_five_failures(client, make_teacher):
    make_teacher("teacher@example.com")
    wrong = {"username": "teacher@example.com", "password": "wrong-password"}

    for _ in range(5):
        assert client.post("/auth/login", data=wrong).status_code == 401

    # now even the CORRECT password is refused, until the window passes
    right = {"username": "teacher@example.com", "password": "password123"}
    blocked = client.post("/auth/login", data=right)
    assert blocked.status_code == 429
    assert "retry-after" in blocked.headers