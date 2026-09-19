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


def current_user_state(token: str):
    return client.post("/current_user_state", json={
        "token": token
    })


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
