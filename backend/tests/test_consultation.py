import pytest


@pytest.fixture
def patient(client, auth_headers):
    """A new patient, rolled back with the rest of the test."""
    response = client.post(
        "/patients",
        json={"name": "Test Patient Echo", "dob": "1975-03-09", "gender": "other"},
        headers=auth_headers,
    )
    return response.json()


def test_create_consultation_returns_201(client, auth_headers, patient):
    response = client.post(
        "/consultation",
        json={
            "patient_id": patient["id"],
            "notes": "Sore throat for two days.",
            "diagnosis_codes": ["j06.9", "R50.9"],
        },
        headers=auth_headers,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["patient"]["id"] == patient["id"]
    assert body["doctor"]["full_name"]
    assert body["notes"] == "Sore throat for two days."
    # Codes are upper-cased and returned sorted.
    assert [d["code"] for d in body["diagnoses"]] == ["J06.9", "R50.9"]


def test_create_consultation_for_unknown_patient_returns_404(client, auth_headers):
    response = client.post(
        "/consultation",
        json={"patient_id": 999999999, "notes": "Check-up.", "diagnosis_codes": ["R50.9"]},
        headers=auth_headers,
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Patient 999999999 was not found."}


def test_create_consultation_with_unknown_code_returns_404(client, auth_headers, patient):
    response = client.post(
        "/consultation",
        json={
            "patient_id": patient["id"],
            "notes": "Check-up.",
            "diagnosis_codes": ["R50.9", "XX99"],
        },
        headers=auth_headers,
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Unknown diagnosis code: XX99."}


def test_create_consultation_without_notes_or_codes_returns_422(
    client, auth_headers, patient
):
    response = client.post(
        "/consultation",
        json={"patient_id": patient["id"], "notes": "  ", "diagnosis_codes": []},
        headers=auth_headers,
    )

    assert response.status_code == 422
    assert response.json()["errors"] == [
        {"field": "notes", "message": "Notes are required."},
        {"field": "diagnosis_codes", "message": "Select at least one diagnosis code."},
    ]


def test_list_returns_a_page(client, auth_headers):
    response = client.get("/consultation", params={"page_size": 5}, headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"items", "total", "page", "page_size"}
    assert body["page"] == 1
    assert body["page_size"] == 5
    assert len(body["items"]) <= 5


def test_list_filters_by_patient_name(client, auth_headers, patient):
    client.post(
        "/consultation",
        json={"patient_id": patient["id"], "notes": "Follow-up.", "diagnosis_codes": ["R05.9"]},
        headers=auth_headers,
    )

    response = client.get(
        "/consultation", params={"patient": "patient echo"}, headers=auth_headers
    )

    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["patient"]["name"] == "Test Patient Echo"


def test_list_filters_by_patient_mrn(client, auth_headers, patient):
    client.post(
        "/consultation",
        json={"patient_id": patient["id"], "notes": "Follow-up.", "diagnosis_codes": ["R05.9"]},
        headers=auth_headers,
    )

    # Lower case and without the "MRN-" part still matches.
    number = patient["mrn"].removeprefix("MRN-")
    response = client.get("/consultation", params={"patient": number}, headers=auth_headers)

    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["patient"]["mrn"] == patient["mrn"]


def test_list_filters_by_diagnosis_code(client, auth_headers, patient):
    created = client.post(
        "/consultation",
        json={"patient_id": patient["id"], "notes": "Dry cough at night.", "diagnosis_codes": ["R05.9"]},
        headers=auth_headers,
    ).json()

    response = client.get("/consultation", params={"diagnosis": "r05.9"}, headers=auth_headers)

    items = response.json()["items"]
    # Other notes may already use this code, so check ours is there
    # and that every result has the code.
    assert created["id"] in [item["id"] for item in items]
    for item in items:
        assert "R05.9" in [d["code"] for d in item["diagnoses"]]


def test_list_filters_by_any_of_several_diagnosis_codes(client, auth_headers, patient):
    cough = client.post(
        "/consultation",
        json={"patient_id": patient["id"], "notes": "Dry cough.", "diagnosis_codes": ["R05.9"]},
        headers=auth_headers,
    ).json()
    fever = client.post(
        "/consultation",
        json={"patient_id": patient["id"], "notes": "Fever.", "diagnosis_codes": ["R50.9"]},
        headers=auth_headers,
    ).json()

    response = client.get(
        "/consultation",
        params={"patient_id": patient["id"], "diagnosis": ["R05.9", "r50.9"]},
        headers=auth_headers,
    )

    assert sorted(item["id"] for item in response.json()["items"]) == sorted([cough["id"], fever["id"]])


def test_list_combines_patient_name_and_diagnosis_code(client, auth_headers, patient):
    client.post(
        "/consultation",
        json={"patient_id": patient["id"], "notes": "Dry cough.", "diagnosis_codes": ["R05.9"]},
        headers=auth_headers,
    )
    client.post(
        "/consultation",
        json={"patient_id": patient["id"], "notes": "Fever.", "diagnosis_codes": ["R50.9"]},
        headers=auth_headers,
    )

    response = client.get(
        "/consultation",
        params={"patient": "patient echo", "diagnosis": "R50.9"},
        headers=auth_headers,
    )

    items = response.json()["items"]
    assert [item["notes"] for item in items] == ["Fever."]


def test_get_one_consultation(client, auth_headers, patient):
    created = client.post(
        "/consultation",
        json={"patient_id": patient["id"], "notes": "Mild fever.", "diagnosis_codes": ["R50.9"]},
        headers=auth_headers,
    ).json()

    response = client.get(f"/consultation/{created['id']}", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == created


def test_get_unknown_consultation_returns_404(client, auth_headers):
    response = client.get("/consultation/999999999", headers=auth_headers)

    assert response.status_code == 404
    assert response.json() == {"detail": "Consultation 999999999 was not found."}


def test_create_consultation_too_far_in_the_past_returns_422(client, auth_headers, patient):
    response = client.post(
        "/consultation",
        json={
            "patient_id": patient["id"],
            "notes": "Check-up.",
            "diagnosis_codes": ["R50.9"],
            "consulted_at": "0001-01-01T00:00:00+05:00",
        },
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_create_consultation_with_true_as_patient_id_returns_422(client, auth_headers):
    response = client.post(
        "/consultation",
        json={"patient_id": True, "notes": "Check-up.", "diagnosis_codes": ["R50.9"]},
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_get_consultation_with_a_huge_id_returns_404(client, auth_headers):
    # Bigger than a 32-bit integer; the ids are BIGINT
    response = client.get("/consultation/2147483648", headers=auth_headers)

    assert response.status_code == 404
