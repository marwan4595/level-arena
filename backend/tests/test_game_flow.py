from fastapi.testclient import TestClient
from backend.app.main import app, game_server
from backend.app.db.database import SessionLocal
from backend.app.db.models import (
    ChatMessageDb,
    MonsterInstanceDb,
    MatchPlayerDb,
    MatchDb,
    GameMapDb,
    MonsterTypeDb,
    UserSessionDb,
    UserDb,
)

client = TestClient(app)

def reset_database():
    db = SessionLocal()
    try:
        db.query(ChatMessageDb).delete()
        db.query(MonsterInstanceDb).delete()
        db.query(MatchPlayerDb).delete()
        db.query(MatchDb).delete()
        db.query(GameMapDb).delete()
        db.query(MonsterTypeDb).delete()
        db.query(UserSessionDb).delete()
        db.query(UserDb).delete()
        db.commit()
    finally:
        db.close()

def reset_game_server():
    """
    Remet le serveur à zéro entre les tests.
    Tolère plusieurs noms d'attributs si ton code a un peu évolué.
    """
    reset_database()
    
    dict_attrs = [
        "matches_by_id",
        "maps_by_id",
        "users_by_id",
        "monster_type_by_id",
        "monster_types_by_id",
        "session_by_token",
        "sessions_by_token",
        "active_match_by_user_id",
    ]

    for attr in dict_attrs:
        value = getattr(game_server, attr, None)
        if isinstance(value, dict):
            value.clear()


def register_user(user_id: str, username: str):
    return client.post("/register", json={
        "user_id": user_id,
        "username": username
    })


def login_user(user_id: str):
    return client.post("/login", json={
        "user_id": user_id
    })


def get_token(response):
    assert response.status_code == 200, response.text
    data = response.json()
    assert "token" in data, f"Réponse login inattendue: {data}"
    return data["token"]


def create_match(match_id: str, token: str, is_public: bool = True, max_players: int = 2, seed=None):
    return client.post(f"/create_match/{match_id}", json={
        "token": token,
        "is_public": is_public,
        "max_players": max_players,
        "seed": seed
    })


def join_match(match_id: str, token: str):
    return client.post(f"/add_player_to_match/{match_id}", json={
        "token": token
    })


def waiting_room_matches():
    return client.get("/waiting_room_matches")


DEFAULT_TEST_LAYOUT = [
    "######",
    "#S...#",
    "#....#",
    "######",
]


def create_map(map_id: str, name: str, tmx_path: str, layout=None):
    return client.post("/create_map", json={
        "map_id": map_id,
        "name": name,
        "tmx_path": tmx_path,
        "layout": layout if layout is not None else DEFAULT_TEST_LAYOUT,
    })


def assign_map_to_match(match_id: str, map_id: str):
    return client.post(f"/assign_map_to_match/{match_id}/{map_id}")


def create_monster_type(
    monster_type_id: str,
    name: str,
    base_hp: int,
    base_damage: int,
    speed: float,
    score_value: int,
):
    return client.post("/create_monster_type", json={
        "monster_type_id": monster_type_id,
        "name": name,
        "base_hp": base_hp,
        "base_damage": base_damage,
        "speed": speed,
        "score_value": score_value
    })


def spawn_monster(match_id: str, monster_type_id: str, monster_instance_id: str, x: int, y: int, current_state: str):
    return client.post(f"/spawn_monster_in_match/{match_id}/{monster_type_id}", json={
        "monster_instance_id": monster_instance_id,
        "x": x,
        "y": y,
        "current_state": current_state
    })


def start_match(match_id: str):
    return client.post(f"/start_match/{match_id}")


def move_player(match_id: str, token: str, direction: str):
    return client.post(f"/move_player/{match_id}", json={
        "token": token,
        "direction": direction
    })


def attack_monsters(match_id: str, token: str):
    return client.post(f"/attack_monsters/{match_id}", json={
        "token": token
    })


def damage_player(match_id: str, monster_instance_id: str, player_id: str):
    return client.post(f"/damage_player/{match_id}", json={
        "monster_instance_id": monster_instance_id,
        "player_id": player_id
    })


def quit_match(match_id: str, token: str):
    return client.post(f"/quit_match/{match_id}", json={
        "token": token
    })


def test_waiting_room_shows_match_when_not_full_and_hides_when_full():
    reset_game_server()

    # User 1
    assert register_user("u_wait_1", "Marwan").status_code == 200
    token1 = get_token(login_user("u_wait_1"))

    # User 2
    assert register_user("u_wait_2", "Ilyas").status_code == 200
    token2 = get_token(login_user("u_wait_2"))

    # User 3
    assert register_user("u_wait_3", "Amine").status_code == 200
    token3 = get_token(login_user("u_wait_3"))

    # Public match with 2 slots
    response = create_match("match_wait", token1, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # Should appear in waiting room because not full yet
    response = waiting_room_matches()
    assert response.status_code == 200, response.text
    data = response.json()
    ids = [match["match_id"] for match in data]
    assert "match_wait" in ids

    # User 2 joins => match becomes full
    response = join_match("match_wait", token2)
    assert response.status_code == 200, response.text

    # Now it should no longer appear in waiting room
    response = waiting_room_matches()
    assert response.status_code == 200, response.text
    data = response.json()
    ids = [match["match_id"] for match in data]
    assert "match_wait" not in ids

    # User 3 cannot join because match is full
    response = join_match("match_wait", token3)
    assert response.status_code == 400, response.text


def test_waiting_room_does_not_show_private_match():
    reset_game_server()

    assert register_user("u_private", "Owner").status_code == 200
    token = get_token(login_user("u_private"))

    response = create_match("match_private", token, is_public=False, max_players=2)
    assert response.status_code == 200, response.text

    response = waiting_room_matches()
    assert response.status_code == 200, response.text
    data = response.json()
    ids = [match["match_id"] for match in data]
    assert "match_private" not in ids


def test_cannot_create_or_join_second_active_match():
    reset_game_server()

    # User 1
    assert register_user("u_active_1", "User1").status_code == 200
    token1 = get_token(login_user("u_active_1"))

    # User 2
    assert register_user("u_active_2", "User2").status_code == 200
    token2 = get_token(login_user("u_active_2"))

    # User 1 creates first active match
    response = create_match("match_active_a", token1, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # User 1 cannot create a second active match
    response = create_match("match_active_b_fail", token1, is_public=True, max_players=2)
    assert response.status_code == 400, response.text

    # User 2 creates another match
    response = create_match("match_active_b", token2, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # User 1 cannot join another active match
    response = join_match("match_active_b", token1)
    assert response.status_code == 400, response.text


def test_full_flow_victory_with_two_players():
    reset_game_server()

    # User 1
    assert register_user("u_v1", "Marwan").status_code == 200
    token1 = get_token(login_user("u_v1"))

    # User 2
    assert register_user("u_v2", "Ilyas").status_code == 200
    token2 = get_token(login_user("u_v2"))

    # Create match and auto-join owner
    response = create_match("match_victory", token1, is_public=True, max_players=2)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["players_count"] == 1
    assert data["owner_user_id"] == "u_v1"

    # Second player joins
    response = join_match("match_victory", token2)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["players_count"] == 2

    # Map
    assert create_map("map_victory", "Arena", "maps/arena.tmx").status_code == 200
    assert assign_map_to_match("match_victory", "map_victory").status_code == 200

    # Monster type with 1 HP => kill in one hit
    assert create_monster_type(
        "mt_victory",
        "Goblin",
        base_hp=1,
        base_damage=5,
        speed=1.0,
        score_value=100
    ).status_code == 200

    # Spawn monster next to where player 1 will end up (1,2) after moving down
    response = spawn_monster("match_victory", "mt_victory", "mi_victory", 2, 2, "idle")
    assert response.status_code == 200, response.text

    # Start match
    response = start_match("match_victory")
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "started"

    # Move player 1
    response = move_player("match_victory", token1, "down")
    assert response.status_code == 200, response.text

    # Kill monster => victory
    response = attack_monsters("match_victory", token1)
    assert response.status_code == 200, response.text
    data = response.json()

    assert data["status"] == "ended"
    assert data["resultat partie"] == "victory"
    assert data["end_reason"] == "all_monsters_dead"
    assert data["ended_at"] is not None
    assert data["monsters"][0]["current_hp"] == 0
    assert data["monsters"][0]["current_state"] == "dead"

    # Score of player 1 increased
    player1 = next(player for player in data["players"] if player["player_id"] == "u_v1")
    assert player1["player_score"] == 100


def test_full_flow_defeat():
    reset_game_server()

    # User
    assert register_user("u_defeat", "Solo").status_code == 200
    token = get_token(login_user("u_defeat"))

    # Create match
    response = create_match("match_defeat", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # Map
    assert create_map("map_defeat", "Dungeon", "maps/dungeon.tmx").status_code == 200
    assert assign_map_to_match("match_defeat", "map_defeat").status_code == 200

    # Strong monster
    assert create_monster_type(
        "mt_defeat",
        "Dragon",
        base_hp=100,
        base_damage=999,
        speed=1.0,
        score_value=500
    ).status_code == 200

    # Spawn monster
    assert spawn_monster("match_defeat", "mt_defeat", "mi_defeat", 3, 3, "idle").status_code == 200

    # Start match
    response = start_match("match_defeat")
    assert response.status_code == 200, response.text

    # Monster attacks player => defeat
    response = damage_player("match_defeat", "mi_defeat", "u_defeat")
    assert response.status_code == 200, response.text
    data = response.json()

    assert data["status"] == "ended"
    assert data["resultat partie"] == "defeat"
    assert data["end_reason"] == "all_players_dead"
    assert data["ended_at"] is not None
    assert data["players"][0]["player_hp"] == 0
    assert data["players"][0]["is_alive"] is False


def test_quit_match_clears_active_match_and_allows_new_match():
    reset_game_server()

    # User
    assert register_user("u_quit", "Quitter").status_code == 200
    token = get_token(login_user("u_quit"))

    # Create match => auto-join
    response = create_match("match_quit", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # Quit
    response = quit_match("match_quit", token)
    assert response.status_code == 200, response.text

    # User should be free again to create another match
    response = create_match("match_after_quit", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text


def test_invalid_token_is_rejected():
    reset_game_server()

    assert register_user("u_token", "TokenUser").status_code == 200
    token = get_token(login_user("u_token"))
    assert create_match("match_token", token, is_public=True, max_players=2).status_code == 200

    # Invalid token when joining
    response = join_match("match_token", "invalid-token")
    assert response.status_code in (400, 404), response.text

    # Invalid token when moving
    response = client.post("/move_player/match_token", json={
        "token": "invalid-token",
        "direction": "up"
    })
    assert response.status_code in (400, 404), response.text
    
def test_logout_invalidates_session():
    reset_game_server()

    # Register + login
    assert register_user("u_logout", "LogoutUser").status_code == 200
    token = get_token(login_user("u_logout"))

    # Logout
    response = client.post("/logout", json={
        "token": token
    })
    assert response.status_code == 200, response.text

    # Old token must no longer work
    response = create_match("match_after_logout", token, is_public=True, max_players=2)
    assert response.status_code in (400, 404), response.text


def test_logout_does_not_clear_active_match():
    reset_game_server()

    # Register + login
    assert register_user("u_logout_active", "LogoutActive").status_code == 200
    token = get_token(login_user("u_logout_active"))

    # Create active match
    response = create_match("match_logout_active", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # Logout
    response = client.post("/logout", json={
        "message": "Déconnection réussie.",
        "token": token,
        "user": "u_logout_active"
    })
    assert response.status_code == 200, response.text

    # Login again
    token2 = get_token(login_user("u_logout_active"))

    # User should still be blocked from creating another active match
    response = create_match("match_second_after_relogin", token2, is_public=True, max_players=2)
    assert response.status_code == 400, response.text
    
def test_profil_returns_user_info():
    reset_game_server()

    # Register + login
    assert register_user("u_profile", "ProfileUser").status_code == 200
    token = get_token(login_user("u_profile"))

    # Profil
    response = client.post("/profil", json={
        "token": token
    })
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["user_id"] == "u_profile"
    assert data["username"] == "ProfileUser"
    assert data["score"] == 0
    
def test_owner_can_save_match():
    reset_game_server()

    # Owner
    assert register_user("u_save", "SaveOwner").status_code == 200
    token = get_token(login_user("u_save"))

    # Create match
    response = create_match("match_save", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # Map
    assert create_map("map_save", "Arena Save", "maps/save.tmx").status_code == 200
    assert assign_map_to_match("match_save", "map_save").status_code == 200

    # Start match
    response = start_match("match_save")
    assert response.status_code == 200, response.text

    # Save match
    response = client.post("/save_match", json={
        "match_id": "match_save",
        "token": token
    })
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["match_id"] == "match_save"
    # A save mid-game is a snapshot only: the match keeps running (status stays "started").
    assert data["status"] == "started"
    assert data["is_saved"] is True
    assert data["saved_at"] is not None
    
def test_non_owner_cannot_save_match():
    reset_game_server()

    # Owner
    assert register_user("u_owner_save", "OwnerSave").status_code == 200
    owner_token = get_token(login_user("u_owner_save"))

    # Other user
    assert register_user("u_other_save", "OtherSave").status_code == 200
    other_token = get_token(login_user("u_other_save"))

    # Owner creates match
    response = create_match("match_owner_save", owner_token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # Map
    assert create_map("map_owner_save", "Arena Owner", "maps/owner.tmx").status_code == 200
    assert assign_map_to_match("match_owner_save", "map_owner_save").status_code == 200

    # Start match
    response = start_match("match_owner_save")
    assert response.status_code == 200, response.text

    # Other user tries to save
    response = client.post("/save_match", json={
        "match_id": "match_owner_save",
        "token": other_token
    })
    assert response.status_code == 400, response.text
    
def test_list_saved_matches_returns_only_owner_saves():
    reset_game_server()

    # Owner
    assert register_user("u_save_list_owner", "OwnerList").status_code == 200
    owner_token = get_token(login_user("u_save_list_owner"))

    # Other user
    assert register_user("u_save_list_other", "OtherList").status_code == 200
    other_token = get_token(login_user("u_save_list_other"))

    # Owner creates match
    response = create_match("match_saved_list", owner_token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # Map
    assert create_map("map_saved_list", "Arena Saved", "maps/saved_list.tmx").status_code == 200
    assert assign_map_to_match("match_saved_list", "map_saved_list").status_code == 200

    # Start match
    response = start_match("match_saved_list")
    assert response.status_code == 200, response.text

    # Save match
    response = client.post("/save_match", json={
        "match_id": "match_saved_list",
        "token": owner_token
    })
    assert response.status_code == 200, response.text

    # Owner sees the saved match
    response = client.post("/list_saved_matches", json={
        "token": owner_token
    })
    assert response.status_code == 200, response.text
    data = response.json()

    ids = [match["match_id"] for match in data]
    assert "match_saved_list" in ids

    # Other user does not see it
    response = client.post("/list_saved_matches", json={
        "token": other_token
    })
    assert response.status_code == 200, response.text
    data = response.json()

    ids = [match["match_id"] for match in data]
    assert "match_saved_list" not in ids
    
def test_owner_can_reload_saved_match():
    reset_game_server()

    # Owner
    assert register_user("u_reload_owner", "ReloadOwner").status_code == 200
    owner_token = get_token(login_user("u_reload_owner"))

    # Create match
    response = create_match("match_reload", owner_token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # Map
    assert create_map("map_reload", "Arena Reload", "maps/reload.tmx").status_code == 200
    assert assign_map_to_match("match_reload", "map_reload").status_code == 200

    # Start match
    response = start_match("match_reload")
    assert response.status_code == 200, response.text
    started_at_before_save = response.json()["started_at"]

    # Owner quits the started match => auto-saved as not_finished
    response = quit_match("match_reload", owner_token)
    assert response.status_code == 200, response.text
    saved_data = response.json()["match"]
    assert saved_data["status"] == "not_finished"
    assert saved_data["is_saved"] is True

    # Reload saved match
    response = client.post("/reload_saved_match/match_reload", json={
        "token": owner_token
    })
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["match_id"] == "match_reload"
    assert data["status"] == "waiting"
    assert data["is_saved"] is False
    # saved_at is intentionally kept after reload, as a trace of when the save happened.
    assert data["saved_at"] is not None
    assert data["end_reason"] is None
    assert data["ended_at"] is None
    assert data["started_at"] == started_at_before_save

    active_match = game_server.get_active_match_for_user("u_reload_owner")
    assert active_match is not None
    assert active_match.match_id == "match_reload"


def test_non_owner_cannot_reload_saved_match():
    reset_game_server()

    # Owner
    assert register_user("u_reload_owner_2", "ReloadOwner2").status_code == 200
    owner_token = get_token(login_user("u_reload_owner_2"))

    # Other user
    assert register_user("u_reload_other", "ReloadOther").status_code == 200
    other_token = get_token(login_user("u_reload_other"))

    # Create match
    response = create_match("match_reload_forbidden", owner_token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    # Map
    assert create_map("map_reload_forbidden", "Arena Reload 2", "maps/reload2.tmx").status_code == 200
    assert assign_map_to_match("match_reload_forbidden", "map_reload_forbidden").status_code == 200

    # Start match
    response = start_match("match_reload_forbidden")
    assert response.status_code == 200, response.text

    # Owner quits the started match => auto-saved as not_finished
    response = quit_match("match_reload_forbidden", owner_token)
    assert response.status_code == 200, response.text

    # Other user cannot reload it
    response = client.post("/reload_saved_match/match_reload_forbidden", json={
        "token": other_token
    })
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

    response = client.post("/reload_saved_match/match_reload_wait", json={
        "token": token
    })
    assert response.status_code == 200, response.text

    response = waiting_room_matches()
    assert response.status_code == 200, response.text
    data = response.json()

    ids = [match["match_id"] for match in data]
    assert "match_reload_wait" in ids
    

def test_auto_victory_clears_active_match_and_allows_new_match():
    reset_game_server()

    assert register_user("u_auto_victory", "AutoVictory").status_code == 200
    token = get_token(login_user("u_auto_victory"))

    response = create_match("match_auto_victory", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_auto_victory", "Arena Auto Victory", "maps/auto_victory.tmx").status_code == 200
    assert assign_map_to_match("match_auto_victory", "map_auto_victory").status_code == 200

    assert create_monster_type(
        "mt_auto_victory",
        "Weak Goblin",
        base_hp=1,
        base_damage=5,
        speed=1.0,
        score_value=100
    ).status_code == 200

    assert spawn_monster(
        "match_auto_victory",
        "mt_auto_victory",
        "mi_auto_victory",
        2,
        1,
        "idle"
    ).status_code == 200

    response = start_match("match_auto_victory")
    assert response.status_code == 200, response.text

    response = attack_monsters("match_auto_victory", token)
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["status"] == "ended"
    assert data["resultat partie"] == "victory"
    assert data["end_reason"] == "all_monsters_dead"

    active_match = game_server.get_active_match_for_user("u_auto_victory")
    assert active_match is None

    ended_match = game_server.get_match("match_auto_victory")
    assert ended_match.score_committed is True

    response = client.post("/profil", json={
        "token": token
    })
    assert response.status_code == 200, response.text
    assert response.json()["score"] == 100

    response = create_match("match_after_auto_victory", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text
    
def test_auto_defeat_clears_active_match_and_allows_new_match():
    reset_game_server()

    assert register_user("u_auto_defeat", "AutoDefeat").status_code == 200
    token = get_token(login_user("u_auto_defeat"))

    response = create_match("match_auto_defeat", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_auto_defeat", "Arena Auto Defeat", "maps/auto_defeat.tmx").status_code == 200
    assert assign_map_to_match("match_auto_defeat", "map_auto_defeat").status_code == 200

    assert create_monster_type(
        "mt_auto_defeat",
        "Strong Dragon",
        base_hp=100,
        base_damage=999,
        speed=1.0,
        score_value=500
    ).status_code == 200

    assert spawn_monster(
        "match_auto_defeat",
        "mt_auto_defeat",
        "mi_auto_defeat",
        5,
        5,
        "idle"
    ).status_code == 200

    response = start_match("match_auto_defeat")
    assert response.status_code == 200, response.text

    response = damage_player("match_auto_defeat", "mi_auto_defeat", "u_auto_defeat")
    assert response.status_code == 200, response.text

    data = response.json()
    assert data["status"] == "ended"
    assert data["resultat partie"] == "defeat"
    assert data["end_reason"] == "all_players_dead"

    active_match = game_server.get_active_match_for_user("u_auto_defeat")
    assert active_match is None

    response = client.post("/profil", json={
        "token": token
    })
    assert response.status_code == 200, response.text
    assert response.json()["score"] == 0

    response = create_match("match_after_auto_defeat", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

def current_user_state(token: str):
    return client.post("/current_user_state", json={
        "token": token
    })
    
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
    
def test_list_maps_returns_empty_list_when_no_maps_exist():
    reset_game_server()

    response = client.get("/list_maps")

    assert response.status_code == 200, response.text
    assert response.json() == []


def test_list_maps_returns_created_maps():
    reset_game_server()

    assert create_map("map_1", "First Map", "maps/first.tmx").status_code == 200
    assert create_map("map_2", "Second Map", "maps/second.tmx").status_code == 200

    response = client.get("/list_maps")

    assert response.status_code == 200, response.text

    data = response.json()
    assert len(data) == 2

    map_ids = [game_map["map_id"] for game_map in data]
    assert "map_1" in map_ids
    assert "map_2" in map_ids


def test_get_map_returns_existing_map():
    reset_game_server()

    assert create_map("map_get", "Map To Get", "maps/get.tmx").status_code == 200

    response = client.get("/get_map/map_get")

    assert response.status_code == 200, response.text

    data = response.json()
    assert data["map_id"] == "map_get"
    assert data["name"] == "Map To Get"
    assert data["tmx_path"] == "maps/get.tmx"


def test_get_map_returns_404_when_map_does_not_exist():
    reset_game_server()

    response = client.get("/get_map/unknown_map")

    assert response.status_code == 404
    assert response.json()["detail"] == "La map n'existe pas."
    
def test_create_match_uses_provided_seed():
    reset_game_server()

    assert register_user("u_seed_custom", "SeedCustom").status_code == 200
    token = get_token(login_user("u_seed_custom"))

    response = create_match(
        "match_seed_custom",
        token,
        is_public=True,
        max_players=2,
        seed=12345
    )

    assert response.status_code == 200, response.text

    data = response.json()
    assert data["match_id"] == "match_seed_custom"
    assert data["seed"] == 12345


def test_create_match_generates_seed_when_not_provided():
    reset_game_server()

    assert register_user("u_seed_auto", "SeedAuto").status_code == 200
    token = get_token(login_user("u_seed_auto"))

    response = create_match(
        "match_seed_auto",
        token,
        is_public=True,
        max_players=2
    )

    assert response.status_code == 200, response.text

    data = response.json()
    assert data["match_id"] == "match_seed_auto"
    assert data["seed"] is not None
    assert isinstance(data["seed"], int)
    
def test_seed_demo_data_creates_default_map_and_monster_types():
    reset_game_server()

    response = client.post("/seed_demo_data")

    assert response.status_code == 200, response.text

    data = response.json()

    assert data["maps_count"] == 1
    assert data["monster_types_count"] == 3

    assert len(data["created_maps"]) == 1
    assert len(data["created_monster_types"]) == 3

    created_map = data["created_maps"][0]
    assert created_map["map_id"] == "demo_arena"
    assert created_map["name"] == "Arène de démonstration"
    assert created_map["map_data"]["layout"]

    monster_type_ids = [
        monster_type["monster_type_id"]
        for monster_type in data["created_monster_types"]
    ]

    assert "goblin" in monster_type_ids
    assert "orc" in monster_type_ids
    assert "slime" in monster_type_ids


def test_seed_demo_data_is_idempotent():
    reset_game_server()

    first_response = client.post("/seed_demo_data")
    assert first_response.status_code == 200, first_response.text

    second_response = client.post("/seed_demo_data")
    assert second_response.status_code == 200, second_response.text

    data = second_response.json()

    assert data["maps_count"] == 1
    assert data["monster_types_count"] == 3

    assert data["created_maps"] == []
    assert data["created_monster_types"] == []
    
def test_list_monster_types_returns_empty_list_when_no_monster_types_exist():
    reset_game_server()

    response = client.get("/list_monster_types")

    assert response.status_code == 200, response.text
    assert response.json() == []


def test_list_monster_types_returns_created_monster_types():
    reset_game_server()

    assert create_monster_type(
        "mt_list_goblin",
        "Gobelin",
        base_hp=30,
        base_damage=5,
        speed=1.0,
        score_value=50
    ).status_code == 200

    assert create_monster_type(
        "mt_list_orc",
        "Orc",
        base_hp=60,
        base_damage=10,
        speed=0.8,
        score_value=100
    ).status_code == 200

    response = client.get("/list_monster_types")

    assert response.status_code == 200, response.text

    data = response.json()
    assert len(data) == 2

    monster_type_ids = [
        monster_type["monster_type_id"]
        for monster_type in data
    ]

    assert "mt_list_goblin" in monster_type_ids
    assert "mt_list_orc" in monster_type_ids


def test_list_monster_types_returns_seeded_monster_types():
    reset_game_server()

    seed_response = client.post("/seed_demo_data")
    assert seed_response.status_code == 200, seed_response.text

    response = client.get("/list_monster_types")

    assert response.status_code == 200, response.text

    data = response.json()
    assert len(data) == 3

    monster_type_ids = [
        monster_type["monster_type_id"]
        for monster_type in data
    ]

    assert "goblin" in monster_type_ids
    assert "orc" in monster_type_ids
    assert "slime" in monster_type_ids