from fastapi import HTTPException

from backend.app.core.game_server_instance import game_server
from backend.app.db.repositories import (
    update_match_end_state,
    update_match_save_state,
    update_match_player_state,
    save_monster_instance_state,
    update_user_score,
)

# fonctions utilisees par plusieurs routers (match, monster, map) et par la boucle
# de fond dans main.py : regroupees ici pour ne pas les dupliquer dans chaque fichier

def clear_active_match_for_players(match):
    for player in match.players_by_id.values():
        game_server.clear_active_match_for_user(player.player_id)

def sync_ended_match_to_db(db, match):
    """Persiste la fin de partie en base (statut, score de chaque joueur) et libere les joueurs."""
    updated_match_db = update_match_end_state(
            db,
            match.match_id,
            match.status,
            match.started,
            match.ended_at,
            match.end_reason,
            match.score_committed
        )
    if updated_match_db is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas en base")

    for player in match.players_by_id.values():
        updated_user_db = update_user_score(db, player.player_id, player.user.score)
        if updated_user_db is None:
            raise HTTPException(status_code=404, detail="l'utilisateur n'existe pas en base")

    clear_active_match_for_players(match)

def save_match_snapshot_to_db(db, match):
    """Persiste un instantane complet du match (etat, joueurs, monstres) pour reprise ulterieure."""
    map_id = None if match.game_map is None else match.game_map.map_id

    updated_match_db = update_match_save_state(
        db,
        match_id=match.match_id,
        is_public=match.is_public,
        max_players=match.max_players,
        map_id=map_id,
        status="not_finished",
        seed=match.seed,
        started=False,
        started_at=match.started_at,
        ended_at=match.ended_at,
        end_reason=match.end_reason,
        is_saved=match.is_saved,
        saved_at=match.saved_at,
        score_committed=match.score_committed
    )
    if updated_match_db is None:
        raise HTTPException(status_code=400, detail="le match n'a pas pu être save en db")

    for player in match.players_by_id.values():
        updated_match_player = update_match_player_state(
            db,
            match_id=match.match_id,
            player_id=player.player_id,
            x=player.x,
            y=player.y,
            hp=player.hp,
            score=player.score,
            is_alive=player.is_alive
        )
        if updated_match_player is None:
            raise HTTPException(status_code=400, detail="le player n'a pas pu être save en db")

    for monster in match.monster_instances_by_id.values():
        saved_monster = save_monster_instance_state(
            db=db,
            match_id=match.match_id,
            monster=monster
        )
        if saved_monster is None:
            raise HTTPException(status_code=400, detail="le monstre n'a pas pu être save en db")

    return True

def monster_spawns_from_layout(layout):
    """Repère chaque 'M' du layout et en fait une zone d'apparition (type de monstre choisi au hasard)."""
    spawns = []

    for y, row in enumerate(layout):
        for x, tile in enumerate(row):
            if tile == "M":
                spawns.append({"x": x, "y": y, "allowed_types": ["goblin", "orc", "slime"]})

    return spawns
