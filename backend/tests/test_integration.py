"""Scenarios de bout en bout traversant plusieurs domaines (match + map + monster)."""

from backend.tests.helpers import (
    client,
    game_server,
    reset_game_server,
    register_user,
    login_user,
    get_token,
    create_match,
    join_match,
    create_map,
    assign_map_to_match,
    create_monster_type,
    spawn_monster,
    start_match,
    move_player,
    attack_monsters,
    damage_player,
)


def test_full_flow_victory_with_two_players():
    reset_game_server()

    assert register_user("u_v1", "Marwan").status_code == 200
    token1 = get_token(login_user("u_v1"))
    assert register_user("u_v2", "Ilyas").status_code == 200
    token2 = get_token(login_user("u_v2"))

    response = create_match("match_victory", token1, is_public=True, max_players=2)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["players_count"] == 1
    assert data["owner_user_id"] == "u_v1"

    response = join_match("match_victory", token2)
    assert response.status_code == 200, response.text
    assert response.json()["players_count"] == 2

    assert create_map("map_victory", "Arena", "maps/arena.tmx").status_code == 200
    assert assign_map_to_match("match_victory", "map_victory").status_code == 200

    # 1 hp -> mort en un coup
    assert create_monster_type(
        "mt_victory", "Goblin", base_hp=1, base_damage=5, speed=1.0, score_value=100
    ).status_code == 200

    response = spawn_monster("match_victory", "mt_victory", "mi_victory", 2, 2, "idle")
    assert response.status_code == 200, response.text

    response = start_match("match_victory")
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "started"

    response = move_player("match_victory", token1, "down")
    assert response.status_code == 200, response.text

    response = attack_monsters("match_victory", token1)
    assert response.status_code == 200, response.text
    data = response.json()

    assert data["status"] == "ended"
    assert data["resultat partie"] == "victory"
    assert data["end_reason"] == "all_monsters_dead"
    assert data["ended_at"] is not None
    assert data["monsters"][0]["current_hp"] == 0
    assert data["monsters"][0]["current_state"] == "dead"

    player1 = next(player for player in data["players"] if player["player_id"] == "u_v1")
    assert player1["player_score"] == 100


def test_full_flow_defeat():
    reset_game_server()

    assert register_user("u_defeat", "Solo").status_code == 200
    token = get_token(login_user("u_defeat"))

    response = create_match("match_defeat", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_defeat", "Dungeon", "maps/dungeon.tmx").status_code == 200
    assert assign_map_to_match("match_defeat", "map_defeat").status_code == 200

    assert create_monster_type(
        "mt_defeat", "Dragon", base_hp=100, base_damage=999, speed=1.0, score_value=500
    ).status_code == 200
    assert spawn_monster("match_defeat", "mt_defeat", "mi_defeat", 3, 3, "idle").status_code == 200

    response = start_match("match_defeat")
    assert response.status_code == 200, response.text

    response = damage_player("match_defeat", "mi_defeat", "u_defeat")
    assert response.status_code == 200, response.text
    data = response.json()

    assert data["status"] == "ended"
    assert data["resultat partie"] == "defeat"
    assert data["end_reason"] == "all_players_dead"
    assert data["ended_at"] is not None
    assert data["players"][0]["player_hp"] == 0
    assert data["players"][0]["is_alive"] is False


def test_auto_victory_clears_active_match_and_allows_new_match():
    reset_game_server()

    assert register_user("u_auto_victory", "AutoVictory").status_code == 200
    token = get_token(login_user("u_auto_victory"))

    response = create_match("match_auto_victory", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text

    assert create_map("map_auto_victory", "Arena Auto Victory", "maps/auto_victory.tmx").status_code == 200
    assert assign_map_to_match("match_auto_victory", "map_auto_victory").status_code == 200

    assert create_monster_type(
        "mt_auto_victory", "Weak Goblin", base_hp=1, base_damage=5, speed=1.0, score_value=100
    ).status_code == 200
    assert spawn_monster("match_auto_victory", "mt_auto_victory", "mi_auto_victory", 2, 1, "idle").status_code == 200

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

    response = client.post("/profil", json={"token": token})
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
        "mt_auto_defeat", "Strong Dragon", base_hp=100, base_damage=999, speed=1.0, score_value=500
    ).status_code == 200
    assert spawn_monster("match_auto_defeat", "mt_auto_defeat", "mi_auto_defeat", 5, 5, "idle").status_code == 200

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

    response = client.post("/profil", json={"token": token})
    assert response.status_code == 200, response.text
    assert response.json()["score"] == 0

    response = create_match("match_after_auto_defeat", token, is_public=True, max_players=2)
    assert response.status_code == 200, response.text
