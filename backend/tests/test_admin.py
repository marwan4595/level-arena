from backend.tests.helpers import client, reset_game_server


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

    monster_type_ids = [mt["monster_type_id"] for mt in data["created_monster_types"]]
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


def test_list_monster_types_returns_seeded_monster_types():
    reset_game_server()

    seed_response = client.post("/seed_demo_data")
    assert seed_response.status_code == 200, seed_response.text

    response = client.get("/list_monster_types")
    assert response.status_code == 200, response.text

    data = response.json()
    assert len(data) == 3
    monster_type_ids = [mt["monster_type_id"] for mt in data]
    assert "goblin" in monster_type_ids
    assert "orc" in monster_type_ids
    assert "slime" in monster_type_ids
