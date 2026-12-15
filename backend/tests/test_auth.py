def test_login_returns_token_and_doctor(client):
    response = client.post(
        "/auth/login", json={"username": "dr.tan", "password": "clinic123"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    assert body["doctor"]["username"] == "dr.tan"


def test_login_with_wrong_password_returns_401(client):
    response = client.post(
        "/auth/login", json={"username": "dr.tan", "password": "wrong-password"}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Incorrect username or password."}


def test_me_returns_the_logged_in_doctor(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["username"] == "dr.tan"


def test_protected_route_without_token_returns_401(client):
    response = client.get("/patients")

    assert response.status_code == 401
