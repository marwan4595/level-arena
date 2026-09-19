from backend.tests.helpers import (
    client,
    reset_game_server,
    register_user,
    login_user,
    get_token,
    current_user_state,
    create_match,
)


def test_register_rejects_duplicate_user_id():
    reset_game_server()

    assert register_user("u_dup", "Premier").status_code == 200
    response = register_user("u_dup", "Deuxieme")
    assert response.status_code == 400, response.text


def test_login_rejects_unknown_user():
    reset_game_server()

    response = login_user("u_never_registered")
    assert response.status_code == 404, response.text


def test_invalid_token_is_rejected():
    reset_game_server()

    assert register_user("u_token", "TokenUser").status_code == 200
    token = get_token(login_user("u_token"))
    assert create_match("match_token", token, is_public=True, max_players=2).status_code == 200

    # Invalid token when joining
    response = client.post("/add_player_to_match/match_token", json={"token": "invalid-token"})
    assert response.status_code in (400, 404), response.text

    # Invalid token when moving
    response = client.post("/move_player/match_token", json={
        "token": "invalid-token",
        "direction": "up"
    })
    assert response.status_code in (400, 404), response.text


def test_logout_invalidates_session():
    reset_game_server()

    assert register_user("u_logout", "LogoutUser").status_code == 200
    token = get_token(login_user("u_logout"))

    response = client.post("/logout", json={"token": token})
    assert response.status_code == 200, response.text

    # Old token must no longer work
    response = create_match("match_after_logout", token, is_public=True, max_players=2)
    assert response.status_code in (400, 404), response.text


def test_logout_does_not_clear_active_match():
    reset_game_server()

    assert register_user("u_logout_active", "LogoutActive").status_code == 200
    token = get_token(login_user("u_logout_active"))

    response = create_match("match_logout_active", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    response = client.post("/logout", json={"token": token})
    assert response.status_code == 200, response.text

    token2 = get_token(login_user("u_logout_active"))

    # User should still be blocked from creating another active match
    response = create_match("match_second_after_relogin", token2, is_public=True, max_players=2)
    assert response.status_code == 400, response.text


def test_profil_returns_user_info():
    reset_game_server()

    assert register_user("u_profile", "ProfileUser").status_code == 200
    token = get_token(login_user("u_profile"))

    response = client.post("/profil", json={"token": token})
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["user_id"] == "u_profile"
    assert data["username"] == "ProfileUser"
    assert data["score"] == 0


def test_current_user_state_returns_user_without_active_match():
    reset_game_server()

    assert register_user("u_state_no_match", "StateNoMatch").status_code == 200
    token = get_token(login_user("u_state_no_match"))

    response = current_user_state(token)
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["user"]["user_id"] == "u_state_no_match"
    assert data["user"]["username"] == "StateNoMatch"
    assert data["user"]["score"] == 0
    assert data["has_active_match"] is False
    assert data["active_match"] is None


def test_current_user_state_returns_active_match():
    reset_game_server()

    assert register_user("u_state_active", "StateActive").status_code == 200
    token = get_token(login_user("u_state_active"))

    response = create_match("match_state_active", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    response = current_user_state(token)
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["user"]["user_id"] == "u_state_active"
    assert data["has_active_match"] is True
    assert data["active_match"] is not None
    assert data["active_match"]["match_id"] == "match_state_active"
    assert data["active_match"]["status"] == "waiting"
