def test_search_by_code_prefix(client, auth_headers):
    response = client.get("/diagnosis", params={"search": "J06"}, headers=auth_headers)

    assert response.status_code == 200
    codes = [d["code"] for d in response.json()]
    assert "J06.9" in codes
    assert all(code.startswith("J06") for code in codes)


def test_search_by_description_is_case_insensitive(client, auth_headers):
    response = client.get("/diagnosis", params={"search": "FEVER"}, headers=auth_headers)

    assert response.status_code == 200
    codes = [d["code"] for d in response.json()]
    assert "R50.9" in codes


def test_empty_search_returns_at_most_20_codes(client, auth_headers):
    response = client.get("/diagnosis", headers=auth_headers)

    assert response.status_code == 200
    results = response.json()
    assert 0 < len(results) <= 20


def test_search_with_no_match_returns_empty_list(client, auth_headers):
    response = client.get("/diagnosis", params={"search": "zzzzzz"}, headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == []
