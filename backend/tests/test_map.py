from backend.tests.helpers import (
    client,
    reset_game_server,
    register_user,
    login_user,
    get_token,
    create_match,
    create_map,
    assign_map_to_match,
)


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


def test_create_map_rejects_duplicate_map_id():
    reset_game_server()

    assert create_map("map_dup", "Premiere", "maps/dup.tmx").status_code == 200
    response = create_map("map_dup", "Deuxieme", "maps/dup.tmx")
    assert response.status_code == 400, response.text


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


def test_assign_map_to_match_derives_monster_spawns_from_layout():
    """
    monster_spawns n'est plus stocké tel quel en base : il doit être recalculé
    depuis le layout ("M") à chaque fois que la map est attachée à un match.
    """
    reset_game_server()

    assert register_user("u_map_spawn", "MapSpawn").status_code == 200
    token = get_token(login_user("u_map_spawn"))
    assert create_match("match_map_spawn", token, is_public=True, max_players=2).status_code == 200

    layout = [
        "#####",
        "#S.M#",
        "#####",
    ]
    assert create_map("map_with_monster", "Avec Monstre", None, layout=layout).status_code == 200

    response = assign_map_to_match("match_map_spawn", "map_with_monster")
    assert response.status_code == 200, response.text

    spawns = response.json()["game_map"]["monster_spawns"]
    assert len(spawns) == 1
    assert spawns[0]["x"] == 3
    assert spawns[0]["y"] == 1
    assert set(spawns[0]["allowed_types"]) == {"goblin", "orc", "slime"}


def test_assign_map_to_match_fails_when_match_does_not_exist():
    reset_game_server()

    assert create_map("map_orphan", "Orphan", "maps/orphan.tmx").status_code == 200

    response = assign_map_to_match("unknown_match", "map_orphan")
    assert response.status_code == 404, response.text


def test_assign_map_to_match_fails_when_map_does_not_exist():
    reset_game_server()

    assert register_user("u_no_map", "NoMap").status_code == 200
    token = get_token(login_user("u_no_map"))
    assert create_match("match_no_map", token, is_public=True, max_players=2).status_code == 200

    response = assign_map_to_match("match_no_map", "unknown_map")
    assert response.status_code == 404, response.text
