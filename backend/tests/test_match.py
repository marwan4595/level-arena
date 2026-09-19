from backend.app.models.match import Match
from backend.app.models.MatchPlayer import MatchPlayer
from backend.app.models.User import User

from backend.tests.helpers import (
    client,
    game_server,
    reset_game_server,
    register_user,
    login_user,
    get_token,
    create_match,
    join_match,
    waiting_room_matches,
    create_map,
    assign_map_to_match,
    start_match,
    quit_match,
)


# --- tests unitaires directs sur Match (pas de HTTP, pas de DB) ---
# Verifient les methodes sorties des routes lors du refactor (is_owner, is_waiting...).

def test_match_is_owner():
    match = Match(match_id="m1", owner_user_id="u1")
    assert match.is_owner("u1") is True
    assert match.is_owner("u2") is False


def test_match_status_predicates():
    match = Match(match_id="m1", status="waiting")
    assert match.is_waiting() is True
    assert match.is_started() is False
    assert match.is_ended() is False

    match.status = "started"
    assert match.is_started() is True
    assert match.is_waiting() is False

    match.status = "ended"
    assert match.is_ended() is True


def test_match_is_active_match():
    match = Match(match_id="m1")
    other_match = Match(match_id="m2")

    assert match.is_active_match(match) is True
    assert match.is_active_match(other_match) is False
    assert match.is_active_match(None) is False


def test_match_has_player():
    user = User(user_id="u1", username="Marwan")
    player = MatchPlayer(player_id="u1", user=user)
    match = Match(match_id="m1", players_by_id={"u1": player})

    assert match.has_player("u1") is True
    assert match.has_player("u2") is False


# --- tests via l'API (routes de match_router.py) ---

def test_waiting_room_shows_match_when_not_full_and_hides_when_full():
    reset_game_server()

    assert register_user("u_wait_1", "Marwan").status_code == 200
    token1 = get_token(login_user("u_wait_1"))
    assert register_user("u_wait_2", "Ilyas").status_code == 200
    token2 = get_token(login_user("u_wait_2"))
    assert register_user("u_wait_3", "Amine").status_code == 200
    token3 = get_token(login_user("u_wait_3"))

    response = create_match("match_wait", token1, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    response = waiting_room_matches()
    ids = [match["match_id"] for match in response.json()]
    assert "match_wait" in ids

    response = join_match("match_wait", token2)
    assert response.status_code == 200, response.text

    response = waiting_room_matches()
    ids = [match["match_id"] for match in response.json()]
    assert "match_wait" not in ids

    response = join_match("match_wait", token3)
    assert response.status_code == 400, response.text


def test_waiting_room_does_not_show_private_match():
    reset_game_server()

    assert register_user("u_private", "Owner").status_code == 200
    token = get_token(login_user("u_private"))

    response = create_match("match_private", token, is_public=False, max_players=2)
    assert response.status_code == 200, response.text

    response = waiting_room_matches()
    ids = [match["match_id"] for match in response.json()]
    assert "match_private" not in ids


def test_cannot_create_or_join_second_active_match():
    reset_game_server()

    assert register_user("u_active_1", "User1").status_code == 200
    token1 = get_token(login_user("u_active_1"))
    assert register_user("u_active_2", "User2").status_code == 200
    token2 = get_token(login_user("u_active_2"))

    response = create_match("match_active_a", token1, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    response = create_match("match_active_b_fail", token1, is_public=True, max_players=2)
    assert response.status_code == 400, response.text

    response = create_match("match_active_b", token2, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    response = join_match("match_active_b", token1)
    assert response.status_code == 400, response.text


def test_create_match_uses_provided_seed():
    reset_game_server()

    assert register_user("u_seed_custom", "SeedCustom").status_code == 200
    token = get_token(login_user("u_seed_custom"))

    response = create_match("match_seed_custom", token, is_public=True, max_players=2, seed=12345)
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["match_id"] == "match_seed_custom"
    assert data["seed"] == 12345


def test_create_match_generates_seed_when_not_provided():
    reset_game_server()

    assert register_user("u_seed_auto", "SeedAuto").status_code == 200
    token = get_token(login_user("u_seed_auto"))

    response = create_match("match_seed_auto", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["match_id"] == "match_seed_auto"
    assert data["seed"] is not None
    assert isinstance(data["seed"], int)


def test_quit_match_clears_active_match_and_allows_new_match():
    reset_game_server()

    assert register_user("u_quit", "Quitter").status_code == 200
    token = get_token(login_user("u_quit"))

    response = create_match("match_quit", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    response = quit_match("match_quit", token)
    assert response.status_code == 200, response.text

    response = create_match("match_after_quit", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text


def test_owner_can_save_match():
    reset_game_server()

    assert register_user("u_save", "SaveOwner").status_code == 200
    token = get_token(login_user("u_save"))

    response = create_match("match_save", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_save", "Arena Save", "maps/save.tmx").status_code == 200
    assert assign_map_to_match("match_save", "map_save").status_code == 200

    response = start_match("match_save")
    assert response.status_code == 200, response.text

    response = client.post("/save_match", json={"match_id": "match_save", "token": token})
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["match_id"] == "match_save"
    # Une sauvegarde en cours de partie n'arrete pas le match (status reste "started").
    assert data["status"] == "started"
    assert data["is_saved"] is True
    assert data["saved_at"] is not None


def test_non_owner_cannot_save_match():
    reset_game_server()

    assert register_user("u_owner_save", "OwnerSave").status_code == 200
    owner_token = get_token(login_user("u_owner_save"))
    assert register_user("u_other_save", "OtherSave").status_code == 200
    other_token = get_token(login_user("u_other_save"))

    response = create_match("match_owner_save", owner_token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_owner_save", "Arena Owner", "maps/owner.tmx").status_code == 200
    assert assign_map_to_match("match_owner_save", "map_owner_save").status_code == 200

    response = start_match("match_owner_save")
    assert response.status_code == 200, response.text

    response = client.post("/save_match", json={"match_id": "match_owner_save", "token": other_token})
    assert response.status_code == 400, response.text


def test_list_saved_matches_returns_only_owner_saves():
    reset_game_server()

    assert register_user("u_save_list_owner", "OwnerList").status_code == 200
    owner_token = get_token(login_user("u_save_list_owner"))
    assert register_user("u_save_list_other", "OtherList").status_code == 200
    other_token = get_token(login_user("u_save_list_other"))

    response = create_match("match_saved_list", owner_token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_saved_list", "Arena Saved", "maps/saved_list.tmx").status_code == 200
    assert assign_map_to_match("match_saved_list", "map_saved_list").status_code == 200

    response = start_match("match_saved_list")
    assert response.status_code == 200, response.text

    response = client.post("/save_match", json={"match_id": "match_saved_list", "token": owner_token})
    assert response.status_code == 200, response.text

    response = client.post("/list_saved_matches", json={"token": owner_token})
    assert response.status_code == 200, response.text
    ids = [match["match_id"] for match in response.json()]
    assert "match_saved_list" in ids

    response = client.post("/list_saved_matches", json={"token": other_token})
    assert response.status_code == 200, response.text
    ids = [match["match_id"] for match in response.json()]
    assert "match_saved_list" not in ids


def test_owner_can_reload_saved_match():
    reset_game_server()

    assert register_user("u_reload_owner", "ReloadOwner").status_code == 200
    owner_token = get_token(login_user("u_reload_owner"))

    response = create_match("match_reload", owner_token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_reload", "Arena Reload", "maps/reload.tmx").status_code == 200
    assert assign_map_to_match("match_reload", "map_reload").status_code == 200

    response = start_match("match_reload")
    assert response.status_code == 200, response.text
    started_at_before_save = response.json()["started_at"]

    response = quit_match("match_reload", owner_token)
    assert response.status_code == 200, response.text
    saved_data = response.json()["match"]
    assert saved_data["status"] == "not_finished"
    assert saved_data["is_saved"] is True

    response = client.post("/reload_saved_match/match_reload", json={"token": owner_token})
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["match_id"] == "match_reload"
    assert data["status"] == "waiting"
    assert data["is_saved"] is False
    # saved_at reste rempli apres reload, comme trace de quand la sauvegarde a eu lieu.
    assert data["saved_at"] is not None
    assert data["end_reason"] is None
    assert data["ended_at"] is None
    assert data["started_at"] == started_at_before_save

    active_match = game_server.get_active_match_for_user("u_reload_owner")
    assert active_match is not None
    assert active_match.match_id == "match_reload"


def test_non_owner_cannot_reload_saved_match():
    reset_game_server()

    assert register_user("u_reload_owner_2", "ReloadOwner2").status_code == 200
    owner_token = get_token(login_user("u_reload_owner_2"))
    assert register_user("u_reload_other", "ReloadOther").status_code == 200
    other_token = get_token(login_user("u_reload_other"))

    response = create_match("match_reload_forbidden", owner_token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_reload_forbidden", "Arena Reload 2", "maps/reload2.tmx").status_code == 200
    assert assign_map_to_match("match_reload_forbidden", "map_reload_forbidden").status_code == 200

    response = start_match("match_reload_forbidden")
    assert response.status_code == 200, response.text

    response = quit_match("match_reload_forbidden", owner_token)
    assert response.status_code == 200, response.text

    response = client.post("/reload_saved_match/match_reload_forbidden", json={"token": other_token})
    assert response.status_code == 400, response.text


def test_reloaded_public_match_appears_in_waiting_room():
    reset_game_server()

    assert register_user("u_reload_wait", "ReloadWait").status_code == 200
    token = get_token(login_user("u_reload_wait"))

    response = create_match("match_reload_wait", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_reload_wait", "Arena Reload Wait", "maps/reload_wait.tmx").status_code == 200
    assert assign_map_to_match("match_reload_wait", "map_reload_wait").status_code == 200

    response = start_match("match_reload_wait")
    assert response.status_code == 200, response.text

    response = quit_match("match_reload_wait", token)
    assert response.status_code == 200, response.text

    response = client.post("/reload_saved_match/match_reload_wait", json={"token": token})
    assert response.status_code == 200, response.text

    response = waiting_room_matches()
    ids = [match["match_id"] for match in response.json()]
    assert "match_reload_wait" in ids
