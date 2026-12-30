import io
from datetime import datetime, timedelta, timezone

import jwt
import pytest

import config

PACKAGE = {
    "package_name": "City Lights",
    "city_name": "Singapore",
    "package_price": 25000,
    "package_total_days": 4,
    "package_category": "Family",
    "package_image": "https://example.com/a.jpg",
}
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 50


def create(client, headers, **changes):
    return client.post("/api/packages", json={**PACKAGE, **changes}, headers=headers)


def test_register_validates_and_rejects_duplicates(client, login):
    bad = client.post("/api/auth/register", json={"name": "", "email": "x", "password": "1"})
    assert bad.status_code == 400
    assert set(bad.get_json()["errors"]) == {"name", "email", "password"}
    login("asha")
    again = {"name": "A", "email": "ASHA@example.com", "password": "password123"}
    assert client.post("/api/auth/register", json=again).status_code == 409


def test_login_never_leaks_password_and_rejects_wrong_one(client, login):
    login("asha")
    wrong = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "nope"})
    assert wrong.status_code == 401
    # a query object instead of text must not match a user
    trick = client.post("/api/auth/login", json={"email": {"$ne": None}, "password": "password123"})
    assert trick.status_code == 401
    right = client.post(
        "/api/auth/login", json={"email": "asha@example.com", "password": "password123"}
    )
    assert "password" not in str(right.get_json()["user"])


def test_changes_need_a_valid_token(client, login):
    login("asha")
    expired = jwt.encode(
        {"sub": "x", "exp": datetime.now(timezone.utc) - timedelta(hours=1)},
        config.JWT_SECRET, algorithm="HS256",
    )
    for headers in ({}, {"Authorization": "Bearer junk"}, {"Authorization": f"Bearer {expired}"}):
        assert create(client, headers).status_code == 401
        assert client.put("/api/packages/1", headers=headers).status_code == 401
        assert client.delete("/api/packages/1", headers=headers).status_code == 401


def test_get_by_city_ignores_case_and_spaces(client, login):
    asha = login("asha")
    create(client, asha)
    create(client, asha, city_name="  kuala   LUMPUR ")
    body = client.get("/api/packages?city_name=KUALA lumpur").get_json()
    assert body["total"] == 1
    assert body["packages"][0]["city_name"] == "Kuala Lumpur"
    assert client.get("/api/packages").get_json()["total"] == 2
    assert client.get("/api/packages?city_name=Paris").get_json()["total"] == 0


@pytest.mark.parametrize("field,value", [
    ("package_name", ""), ("city_name", " "), ("package_price", 0), ("package_price", "nan"),
    ("package_price", "abc"), ("package_total_days", 2.5), ("package_total_days", 0),
    ("package_category", "Pets"), ("package_image", "javascript:alert(1)"),
])
def test_create_validation(client, login, field, value):
    response = create(client, login("asha"), **{field: value})
    assert response.status_code == 400
    assert list(response.get_json()["errors"]) == [field]


def test_update_changes_only_sent_fields(client, login):
    asha = login("asha")
    package = create(client, asha).get_json()["package"]
    url = f"/api/packages/{package['id']}"
    assert client.put(url, json={"package_price": 19999}, headers=asha).status_code == 200
    saved = client.get("/api/packages").get_json()["packages"][0]
    assert saved == {**package, "package_price": 19999}
    assert client.put(url, json={}, headers=asha).status_code == 400


def test_only_the_creator_can_update_or_delete(client, login):
    asha, ravi = login("asha"), login("ravi")
    url = f"/api/packages/{create(client, asha).get_json()['package']['id']}"
    assert client.put(url, json={"package_price": 1}, headers=ravi).status_code == 403
    assert client.delete(url, headers=ravi).status_code == 403
    assert client.delete(url, headers=asha).status_code == 200
    assert client.delete(url, headers=asha).status_code == 404


def test_image_upload_replace_and_cleanup(client, login, tmp_path):
    asha = login("asha")
    fields = {k: v for k, v in PACKAGE.items() if k != "package_image"}

    def upload(content, name="photo.png"):
        return {**fields, "package_image": (io.BytesIO(content), name)}

    fake = client.post("/api/packages", data=upload(b"<script>"), headers=asha)
    assert fake.status_code == 400 and not list(tmp_path.iterdir())

    package = client.post("/api/packages", data=upload(PNG), headers=asha).get_json()["package"]
    assert client.get(package["package_image"]).data == PNG

    url = f"/api/packages/{package['id']}"
    new = client.put(url, data=upload(PNG), headers=asha).get_json()["package"]
    assert new["package_image"] != package["package_image"]
    assert len(list(tmp_path.iterdir())) == 1
    client.delete(url, headers=asha)
    assert not list(tmp_path.iterdir())

    huge = client.post("/api/packages", data=upload(PNG + b"0" * 6_000_000), headers=asha)
    assert huge.status_code == 413
