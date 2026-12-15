from datetime import date, timedelta


def test_create_patient_returns_201_with_id(client, auth_headers):
    response = client.post(
        "/patients",
        json={"name": "Test Patient Alpha", "dob": "1990-05-17", "gender": "female"},
        headers=auth_headers,
    )

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["mrn"] == f"MRN-{body['id']:06d}"
    assert body["name"] == "Test Patient Alpha"
    assert body["dob"] == "1990-05-17"
    assert body["gender"] == "female"


def test_search_finds_a_created_patient_by_part_of_the_name(client, auth_headers):
    client.post(
        "/patients",
        json={"name": "Test Patient Bravo", "dob": "1985-01-02", "gender": "male"},
        headers=auth_headers,
    )

    response = client.get("/patients", params={"search": "patient bra"}, headers=auth_headers)

    assert response.status_code == 200
    names = [p["name"] for p in response.json()]
    assert names == ["Test Patient Bravo"]


def test_search_finds_a_patient_by_mrn(client, auth_headers):
    created = client.post(
        "/patients",
        json={"name": "Test Patient Foxtrot", "dob": "1979-11-30", "gender": "female"},
        headers=auth_headers,
    ).json()

    response = client.get("/patients", params={"search": created["mrn"].lower()}, headers=auth_headers)

    assert [p["id"] for p in response.json()] == [created["id"]]


def test_create_patient_with_blank_name_returns_422(client, auth_headers):
    response = client.post(
        "/patients",
        json={"name": "   ", "dob": "1990-05-17", "gender": "female"},
        headers=auth_headers,
    )

    assert response.status_code == 422
    body = response.json()
    assert body["detail"] == "Some of the submitted values are invalid."
    assert body["errors"] == [{"field": "name", "message": "Name is required."}]


def test_create_patient_with_future_dob_returns_422(client, auth_headers):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    response = client.post(
        "/patients",
        json={"name": "Test Patient Charlie", "dob": tomorrow, "gender": "male"},
        headers=auth_headers,
    )

    assert response.status_code == 422
    assert response.json()["errors"] == [
        {"field": "dob", "message": "Date of birth cannot be in the future."}
    ]


def test_create_patient_with_unknown_gender_returns_422(client, auth_headers):
    response = client.post(
        "/patients",
        json={"name": "Test Patient Delta", "dob": "1990-05-17", "gender": "unknown"},
        headers=auth_headers,
    )

    assert response.status_code == 422
    errors = response.json()["errors"]
    assert len(errors) == 1
    assert errors[0]["field"] == "gender"
    assert errors[0]["message"].startswith("Must be one of")


def test_search_with_a_nul_character_returns_422(client, auth_headers):
    # Postgres text cannot hold a NUL character
    response = client.get("/patients", params={"search": "tan\x00"}, headers=auth_headers)

    assert response.status_code == 422
