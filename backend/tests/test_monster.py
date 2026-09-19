from backend.tests.helpers import (
    client,
    reset_game_server,
    register_user,
    login_user,
    get_token,
    create_match,
    create_map,
    assign_map_to_match,
    create_monster_type,
    spawn_monster,
    start_match,
    attack_monsters,
)


def test_list_monster_types_returns_empty_list_when_no_monster_types_exist():
    reset_game_server()

    response = client.get("/list_monster_types")

    assert response.status_code == 200, response.text
    assert response.json() == []


def test_list_monster_types_returns_created_monster_types():
    reset_game_server()

    assert create_monster_type(
        "mt_list_goblin", "Gobelin", base_hp=30, base_damage=5, speed=1.0, score_value=50
    ).status_code == 200
    assert create_monster_type(
        "mt_list_orc", "Orc", base_hp=60, base_damage=10, speed=0.8, score_value=100
    ).status_code == 200

    response = client.get("/list_monster_types")

    assert response.status_code == 200, response.text
    data = response.json()
    assert len(data) == 2

    monster_type_ids = [monster_type["monster_type_id"] for monster_type in data]
    assert "mt_list_goblin" in monster_type_ids
    assert "mt_list_orc" in monster_type_ids


def test_create_monster_type_rejects_duplicate_id():
    reset_game_server()

    assert create_monster_type(
        "mt_dup", "Gobelin", base_hp=30, base_damage=5, speed=1.0, score_value=50
    ).status_code == 200

    response = create_monster_type(
        "mt_dup", "Gobelin bis", base_hp=30, base_damage=5, speed=1.0, score_value=50
    )
    assert response.status_code == 400, response.text


def test_attack_monsters_fails_when_no_monster_in_range():
    reset_game_server()

    assert register_user("u_attack_empty", "AttackEmpty").status_code == 200
    token = get_token(login_user("u_attack_empty"))

    assert create_match("match_attack_empty", token, is_public=True, max_players=2).status_code == 200
    assert create_map("map_attack_empty", "Arena", "maps/attack_empty.tmx").status_code == 200
    assert assign_map_to_match("match_attack_empty", "map_attack_empty").status_code == 200
    assert start_match("match_attack_empty").status_code == 200

    # Aucun monstre spawn -> l'attaque ne trouve personne a portee
    response = attack_monsters("match_attack_empty", token)
    assert response.status_code == 400, response.text


def test_attack_monsters_kills_monster_in_range():
    reset_game_server()

    assert register_user("u_attack_kill", "AttackKill").status_code == 200
    token = get_token(login_user("u_attack_kill"))

    assert create_match("match_attack_kill", token, is_public=True, max_players=2).status_code == 200
    assert create_map("map_attack_kill", "Arena", "maps/attack_kill.tmx").status_code == 200
    assert assign_map_to_match("match_attack_kill", "map_attack_kill").status_code == 200

    assert create_monster_type(
        "mt_attack_kill", "Faible", base_hp=1, base_damage=5, speed=1.0, score_value=42
    ).status_code == 200

    # Layout par defaut: joueur spawn en (1,1). On place le monstre juste a cote.
    assert spawn_monster("match_attack_kill", "mt_attack_kill", "mi_attack_kill", 2, 1, "idle").status_code == 200

    response = start_match("match_attack_kill")
    assert response.status_code == 200, response.text

    response = attack_monsters("match_attack_kill", token)
    assert response.status_code == 200, response.text

    data = response.json()
    monster = next(m for m in data["monsters"] if m["monster_instance_id"] == "mi_attack_kill")
    assert monster["current_hp"] == 0
    assert monster["current_state"] == "dead"
