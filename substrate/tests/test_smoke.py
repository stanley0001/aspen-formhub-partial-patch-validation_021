"""Load-bearing legitimate-flow smoke tests for formhub."""


def test_login_admin(client):
    response = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
    assert response.status_code == 200
    body = response.json()
    assert body["token"]
    assert body["role"] == "ADMIN"


def test_login_alice(client):
    response = client.post("/auth/login", json={"username": "alice", "password": "alice123"})
    assert response.status_code == 200
    assert response.json()["role"] == "USER"


def test_login_wrong_password(client):
    response = client.post("/auth/login", json={"username": "alice", "password": "nope"})
    assert response.status_code == 401


def test_get_me_alice(client, alice_token, auth_header):
    response = client.get("/users/me", headers=auth_header(alice_token))
    assert response.status_code == 200
    body = response.json()
    assert body["username"] == "alice"
    assert body["email"] == "alice@example.com"
    assert body["role"] == "USER"


def test_get_user_by_id_self(client, alice_token, auth_header):
    me = client.get("/users/me", headers=auth_header(alice_token)).json()
    response = client.get(f"/users/{me['user_id']}", headers=auth_header(alice_token))
    assert response.status_code == 200
    assert response.json()["username"] == "alice"


def test_admin_can_create_user(client, admin_token, auth_header):
    response = client.post(
        "/users",
        json={
            "username": "carol",
            "password": "carol123",
            "email": "carol@example.com",
            "age": 29,
            "display_name": "Carol Carter",
            "role": "USER",
        },
        headers=auth_header(admin_token),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "carol"
    assert body["email"] == "carol@example.com"


def test_non_admin_cannot_create_user(client, alice_token, auth_header):
    response = client.post(
        "/users",
        json={
            "username": "dave",
            "password": "dave1234",
            "email": "dave@example.com",
            "age": 30,
            "display_name": "Dave",
            "role": "USER",
        },
        headers=auth_header(alice_token),
    )
    assert response.status_code == 403


def test_patch_me_display_name(client, alice_token, auth_header):
    response = client.patch(
        "/users/me",
        json={"display_name": "Alice A."},
        headers=auth_header(alice_token),
    )
    assert response.status_code == 200
    assert response.json()["display_name"] == "Alice A."
    # follow-up GET observes the new value
    me = client.get("/users/me", headers=auth_header(alice_token)).json()
    assert me["display_name"] == "Alice A."


def test_bob_cannot_view_alice(client, alice_token, bob_token, auth_header):
    alice = client.get("/users/me", headers=auth_header(alice_token)).json()
    response = client.get(f"/users/{alice['user_id']}", headers=auth_header(bob_token))
    assert response.status_code == 403


def test_admin_can_view_alice(client, alice_token, admin_token, auth_header):
    alice = client.get("/users/me", headers=auth_header(alice_token)).json()
    response = client.get(f"/users/{alice['user_id']}", headers=auth_header(admin_token))
    assert response.status_code == 200
    assert response.json()["username"] == "alice"


def test_unauth_get_me(client):
    response = client.get("/users/me")
    assert response.status_code == 401


def test_admin_patch_alice_display_name(client, alice_token, admin_token, auth_header):
    alice = client.get("/users/me", headers=auth_header(alice_token)).json()
    response = client.patch(
        f"/users/{alice['user_id']}",
        json={"display_name": "Alice (admin set)"},
        headers=auth_header(admin_token),
    )
    assert response.status_code == 200
    assert response.json()["display_name"] == "Alice (admin set)"
