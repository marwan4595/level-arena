from backend.app.core.game_server_instance import game_server
from backend.app.core.match_helpers import monster_spawns_from_layout, sync_ended_match_to_db, clear_active_match_for_players, save_match_snapshot_to_db
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from backend.app.db.database import SessionLocal, get_db
from backend.app.db.repositories import delete_waiting_match_db, create_monster_instance_db, delete_match_player_db, get_monster_instance_db_by_id, list_match_player_dbs_by_match, list_monster_instance_dbs_by_match, list_saved_match_dbs_by_owner, save_monster_instance_state, update_match_end_state, update_match_player_state, update_match_reload_state, update_match_save_state, update_match_start_state, create_user_session, delete_session, get_match_db_by_id, get_match_player_db, get_user_by_id, create_user, get_user_by_token, get_map_by_id, list_game_maps, create_game_map, update_game_map_layout, get_monster_type_by_id, list_monster_type_dbs, create_monster_type_db, create_match_db, create_match_player_db, update_match_map_id, update_monster_instance_state, update_user_score

from backend.app.models.MatchPlayer import MatchPlayer
from backend.app.models.User import User
from backend.app.models.map import GameMap
from backend.app.models.match import Match
from backend.app.models.monster_instance import MonsterInstance
from backend.app.models.monster_state import MonsterState
from backend.app.models.monster_type import MonsterType
from backend.app.realtime.socket_server import emit_match_state, emit_public_matches_state, emit_match_cancelled
from backend.app.schemas.match_requests import CreateMatchRequest, SaveMatchRequest
from backend.app.schemas.player_requests import AddPlayerToMatchRequest, DamagePlayerRequest, MovePlayerRequest, PlayerQuitMatchRequest
from backend.app.schemas.user_requests import CreateUserRequest, GetProfilRequest, LoginRequest, LogoutRequest

match_router = APIRouter()



@match_router.post("/create_match/{match_id}")
async def create_match(match_id, data:CreateMatchRequest, db:Session = Depends(get_db)):
    user_db = get_user_by_token(db, data.token)
    
    if user_db is None:
        raise HTTPException(status_code=404, detail="utilisateur introuvable")
    
    user = User(
        user_id=user_db.user_id,
        username=user_db.username,
        score=user_db.score
    )
    
    existing_match = get_match_db_by_id(db, match_id)
    
    if existing_match : 
        raise HTTPException(status_code=400, detail="Le match existe déjà.")
    
    active_match = game_server.get_active_match_for_user(user.user_id)
    if active_match is not None:
        raise HTTPException(status_code=400, detail="Vous participez déjà à une partie en cours.")
    
    match = game_server.create_match(match_id, user.user_id, data.is_public, data.max_players, data.seed )
    
    create_match_db(
        db,
        match.match_id,
        user.user_id,
        match.seed,
        is_public=match.is_public,
        max_players=match.max_players,
    )
    
    player = MatchPlayer(player_id = user.user_id, user = user)
    player_added = match.add_player(player)
    
    if not player_added:
        raise HTTPException(
            status_code=400, detail="le joueur n'a pas pu être ajouté"
        )
    
    create_match_player_db(db, match_id, user.user_id)
        
    game_server.set_active_match_for_user(user.user_id, match.match_id)
    
    await emit_public_matches_state()
    
    return match.match_info()

@match_router.get("/waiting_room_matches")
def waiting_room_matches():
    return game_server.list_public_waiting_matches() 
        
@match_router.get("/get_match_info/{match_id}")
def get_match_info(match_id, db:Session = Depends(get_db)):
    match = game_server.get_match(match_id)
    
    if match is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas")
    
    return match.match_info()

def monster_type_db_to_domain(monster_type_db):
    return MonsterType(
        monster_type_id=monster_type_db.monster_type_id,
        name=monster_type_db.name,
        base_hp=monster_type_db.base_hp,
        base_damage=monster_type_db.base_damage,
        speed=monster_type_db.speed,
        score_value=monster_type_db.score_value
    )

def load_monster_types_in_game_server(db):
    monster_type_dbs = list_monster_type_dbs(db)
    
    for monster_type_db in monster_type_dbs:
        monster_type = monster_type_db_to_domain(monster_type_db)
        game_server.create_monster_type(monster_type)

@match_router.post("/start_match/{match_id}")
async def start_match(match_id, db:Session = Depends(get_db)):
    match = game_server.get_match(match_id)
    
    if(match is None):
        raise HTTPException(status_code=404, detail="le match n'existe pas")
    
    load_monster_types_in_game_server(db)
    
    game_started = match.start_match()
    
    if not game_started:
        raise HTTPException(status_code=400, detail="Le match ne peut pas être démarré.")
    
    if len(match.monster_instances_by_id) == 0 :
        monsters_spawned = game_server.spawn_monsters_from_map(match)
    
        if not monsters_spawned:
            raise HTTPException(status_code=400, detail="Impossible de générer les monstres depuis la map.")
    
    updated_match_db = update_match_start_state(db, match_id, match.status, match.started, match.started_at)
    
    if updated_match_db is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas en base")
    
    await emit_public_matches_state()
    await emit_match_state(match_id)
    
    return match.match_info()

@match_router.post("/end_match/{match_id}")
def end_match(match_id, db:Session = Depends(get_db)):
    match = game_server.get_match(match_id)
    
    if(match is None):
        raise HTTPException(status_code=404, detail="le match n'existe pas")
    
    game_ended = match.end_match()
    
    if not game_ended:
        raise HTTPException(status_code=400, detail="Le match n'a pas pu se terminer.")
    
    sync_ended_match_to_db(db, match)
    
    return match.match_info()

# MATCH_PLAYER

@match_router.post("/add_player_to_match/{match_id}")
async def add_player_to_match(match_id, data:AddPlayerToMatchRequest, db:Session = Depends(get_db)):
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="l'utilisateur n'existe pas")
    
    user = User(
        user_id=user_db.user_id,
        username=user_db.username,
        score=user_db.score
    )
    
    match = game_server.get_match(match_id)
    if(match is None):
        raise HTTPException(status_code=404, detail="la partie avec ce match_id n'existe pas")
    
    active_match = game_server.get_active_match_for_user(user.user_id)
    if active_match is not None:
        raise HTTPException(status_code=400, detail="Vous participez déjà à une partie en cours.")
    
    # présent en base = ce joueur a déjà participé à ce match (ancienne session, avant
    # un reload) : on restaure sa ligne au lieu de le traiter comme un joueur neuf
    existing_in_match_db = get_match_player_db(db, match_id, user_db.user_id)

    player = MatchPlayer(player_id = user.user_id, user = user)
    player_added = match.add_player(player)

    if not player_added:
            raise HTTPException(
                status_code=400, detail="le joueur n'a pas pu être ajouté"
            )

    if existing_in_match_db is not None:
        player_db = existing_in_match_db

        player.x = player_db.x
        player.y = player_db.y
        player.hp = player_db.hp
        player.score = player_db.score
        player.is_alive = player_db.is_alive
    else:
        create_match_player_db(db, match_id, user.user_id,) # vrai nouveau joueur -> nouvelle ligne
    
    game_server.set_active_match_for_user(user.user_id, match.match_id)
    
    await emit_public_matches_state()
    await emit_match_state(match_id)
    
    return match.match_info()

@match_router.post("/leave_waiting_match/{match_id}")
async def leave_waiting_match(
    match_id: str,
    data: GetProfilRequest,
    db: Session = Depends(get_db)
):
    user_db = get_user_by_token(db, data.token)

    if user_db is None:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable.")

    match = game_server.get_match(match_id)

    if match is None:
        raise HTTPException(status_code=404, detail="Le match n'existe pas.")

    if match.status != "waiting":
        raise HTTPException(status_code=400, detail="Le match n'a pas le statut waiting.")

    if user_db.user_id == match.owner_user_id:
        raise HTTPException(status_code=400, detail="L'admin ne peut pas quitter la salle avec cette route.")

    if user_db.user_id not in match.players_by_id:
        raise HTTPException(status_code=400, detail="Le joueur ne fait pas partie de ce match.")

    player_deleted = delete_match_player_db(db, match.match_id, user_db.user_id)

    if not player_deleted:
        raise HTTPException(status_code=400, detail="Le joueur n'a pas pu être supprimé de la partie en DB.")

    match.players_by_id.pop(user_db.user_id, None)
    game_server.clear_active_match_for_user(user_db.user_id)
    
    await emit_public_matches_state()
    await emit_match_state(match_id)

    return {
        "message": "Le joueur a quitté la salle d'attente.",
        "match_id": match_id,
        "user_id": user_db.user_id,
        "match": match.match_info()
    }

@match_router.post("/damage_player/{match_id}")
def damage_player(match_id, data:DamagePlayerRequest, db:Session = Depends(get_db)):
    match = game_server.get_match(match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas")
    
    player_damage = match.damage_player(data.monster_instance_id, data.player_id)
    if not player_damage:
        raise HTTPException(status_code=400, detail="le joueur n'a pas subi d'attaque")
    
    if match.status == "ended":
        sync_ended_match_to_db(db, match)
    
    return match.match_info()

@match_router.post("/move_player/{match_id}")
async def move_player(match_id, data:MovePlayerRequest, db:Session = Depends(get_db)):
    match = game_server.get_match(match_id)
    
    if match is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas")
    
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="L'utilisateur n'existe pas.")
    
    active_match = game_server.get_active_match_for_user(user_db.user_id)

    if active_match is None or active_match.match_id != match_id:
        raise HTTPException(status_code=400, detail="Ce match n'est pas le match actif du joueur.")
    
    if match.status != "started":
        raise HTTPException(status_code=400, detail="La partie n'est pas démarrée.")
    
    player_id = user_db.user_id
    
    if player_id not in match.players_by_id:
        raise HTTPException(status_code=403, detail="Le joueur ne fait pas partie de ce match.")
    
    result = match.move_player(player_id, data.direction)
    
    if not result:
        raise HTTPException(status_code=400, detail="impossible de bouger le player")
    
    await emit_match_state(match.match_id)
    
    return match.match_info()

@match_router.post("/quit_match/{match_id}")
async def quit_match(match_id: str, data: PlayerQuitMatchRequest, db: Session = Depends(get_db)):
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="L'utilisateur n'existe pas.")
    
    match = game_server.get_match(match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas")
    
    active_match = game_server.get_active_match_for_user(user_db.user_id)
    if active_match is None or active_match.match_id != match_id:
        raise HTTPException(status_code=400, detail="Le joueur ne fait pas partie de ce match")

    if user_db.user_id == match.owner_user_id:

        if match.can_save():
            match.save_match()
            save_match_snapshot_to_db(db, match)

        clear_active_match_for_players(match)
        game_server.remove_match(match_id)

        await emit_match_cancelled(match_id)
        
        return {
            "message": "L'admin a quitté la partie.",
            "match": match.match_info()
        }

    player_removed = match.remove_player_in_match(user_db.user_id)
    if not player_removed:
        raise HTTPException(status_code=400, detail="Le joueur n'a pas pu quitter le match")
    
    game_server.clear_active_match_for_user(user_db.user_id)

    deleted_player_db = delete_match_player_db(db, match_id, user_db.user_id)
    if not deleted_player_db:
        raise HTTPException(status_code=400, detail="Le joueur n'a pas pu être supprimé en DB")
    
    return {
        "message": "Le joueur a quitté la partie et est considéré comme ayant abandonné.",
        "player_removed": user_db.user_id,
        "match": match.match_info()
    }
    
@match_router.post("/cancel_waiting_match/{match_id}")
async def cancel_waiting_match(
    match_id: str,
    data: PlayerQuitMatchRequest,
    db: Session = Depends(get_db)
):
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="L'utilisateur n'existe pas.")

    match = game_server.get_match(match_id)
    if match is None:
        raise HTTPException(status_code=404, detail="Le match n'existe pas en mémoire.")

    active_match = game_server.get_active_match_for_user(user_db.user_id)
    if active_match is None or active_match.match_id != match_id:
        raise HTTPException(status_code=400, detail="Le joueur ne fait pas partie de ce match.")

    if user_db.user_id != match.owner_user_id:
        raise HTTPException(status_code=403, detail="Seul l'owner peut annuler la partie.")

    if match.status != "waiting":
        raise HTTPException(status_code=400, detail="Seule une partie en attente peut être annulée.")

    player_ids = list(match.players_by_id.keys())

    if match.saved_at is None:
        deleted_match_db = delete_waiting_match_db(db, match_id)
        if not deleted_match_db:
            raise HTTPException(status_code=400, detail="Le match n'a pas pu être supprimé de la DB.")
    else:
        # match issu d'un reload jamais redémarré : on le remet en état sauvegardé
        # plutôt que de le supprimer, pour qu'il réapparaisse dans les sauvegardes
        match.is_saved = True
        match.status = "not_finished"
        save_match_snapshot_to_db(db, match)

    for player_id in player_ids:
        game_server.clear_active_match_for_user(player_id)

    removed_match = game_server.remove_match(match_id)
    if removed_match is None:
        raise HTTPException(status_code=400, detail="Le match n'a pas pu être supprimé du serveur.")
    
    await emit_match_cancelled(match_id)
    
    await emit_public_matches_state()

    return {
        "message": "La partie en attente a été annulée.",
        "match_id": match_id,
        "players_released": player_ids
    }


@match_router.post("/save_match")
def save_match(data: SaveMatchRequest, db:Session = Depends(get_db)):
    user_db = get_user_by_token(db, data.token)
    
    if user_db is None:
        raise HTTPException(status_code=404, detail="utilisateur introuvable")
    
    match = game_server.get_match(data.match_id)
    if match is None:
        raise HTTPException(status_code=400, detail="ce match n'existe pas")
    
    if user_db.user_id != match.owner_user_id:
        raise HTTPException(status_code=400, detail="seul l'admin du match peut save")
    
    saved = match.mark_saved_snapshot()
    
    if not saved:
        raise HTTPException(status_code=400, detail="le match n'a pas pu être save")
    
    save_match_snapshot_to_db(db, match)

    return match.match_info()

@match_router.post("/list_saved_matches")
def list_saved_matches(data: GetProfilRequest, db:Session = Depends(get_db)):
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="L'utilisateur n'existe pas.")
    
    saved_matches = list_saved_match_dbs_by_owner(db, user_db.user_id)
            
    return [match_db.saved_match_info() for match_db in saved_matches]

@match_router.post("/reload_saved_match/{match_id}")
async def reload_saved_match(match_id: str, data: GetProfilRequest, db: Session = Depends(get_db)):
    user_db = get_user_by_token(db, data.token)
    if user_db is None:
        raise HTTPException(status_code=404, detail="L'utilisateur n'existe pas.")
    
    match_db = get_match_db_by_id(db, match_id)
    if match_db is None:
        raise HTTPException(status_code=404, detail="le match n'existe pas")
    
    if match_db.owner_user_id != user_db.user_id:
        raise HTTPException(status_code=400, detail="Le user n'est pas le owner du match")
    
    active_match = game_server.get_active_match_for_user(user_db.user_id)
    if active_match is not None:
        raise HTTPException(status_code=400, detail="Vous participez déjà à une partie en cours.")
    
    if not match_db.is_saved or match_db.status != "not_finished":
        raise HTTPException(status_code=400, detail="pas un match sauvegardé")
    
    game_map = None

    if match_db.map_id is not None:
        game_map_db = get_map_by_id(db, match_db.map_id)
        if game_map_db is None:
            raise HTTPException(status_code=404, detail="la map du match n'existe pas en base")

        map_data = game_map_db.map_data or {}
        layout = map_data.get("layout", [])
        monster_spawns = monster_spawns_from_layout(layout)

        game_map = GameMap(
            map_id=game_map_db.map_id,
            name=game_map_db.name,
            layout=layout,
            tmx_path=game_map_db.tmx_path,
            monster_spawns=monster_spawns
        )
    
    players_by_id = {}

    # la base garde tous les anciens joueurs (position, score), mais seul l'owner
    # revient "présent" en mémoire : un ancien joueur doit rejoindre explicitement
    # (add_player_to_match restaure alors sa ligne au lieu de le traiter en nouveau)
    match_players_db = list_match_player_dbs_by_match(db, match_id)
    for player_db in match_players_db:
        player_user_db = get_user_by_id(db, player_db.player_id)
        if player_db.player_id == match_db.owner_user_id: # les autres restent en base, pas rechargés ici
            if player_user_db is None:
                raise HTTPException(status_code=404, detail="un joueur du match n'existe pas en base")

            user = User(player_user_db.user_id, player_user_db.username)
            user.score = player_user_db.score

            player = MatchPlayer(
                player_id=player_db.player_id,
                user=user
            )

            player.x = player_db.x
            player.y = player_db.y
            player.hp = player_db.hp
            player.score = player_db.score
            player.is_alive = player_db.is_alive

            players_by_id[player.player_id] = player
    
    monster_instances_by_id = {}

    monster_instances_db = list_monster_instance_dbs_by_match(db, match_id)
    for monster_db in monster_instances_db:
        monster_type_db = get_monster_type_by_id(db, monster_db.monster_type_id)
        if monster_type_db is None:
            raise HTTPException(status_code=404, detail="un type de monstre du match n'existe pas en base")

        monster_type = MonsterType(
            monster_type_id=monster_type_db.monster_type_id,
            name=monster_type_db.name,
            base_hp=monster_type_db.base_hp,
            base_damage=monster_type_db.base_damage,
            speed=monster_type_db.speed,
            score_value=monster_type_db.score_value
        )

        monster_instance = MonsterInstance(
            monster_db.monster_instance_id,
            monster_type,
            monster_db.x,
            monster_db.y,
            MonsterState(monster_db.current_state)
        )

        monster_instance.current_hp = monster_db.current_hp

        monster_instances_by_id[monster_instance.monster_instance_id] = monster_instance
    
    match = Match(
        match_id=match_db.match_id,
        owner_user_id=match_db.owner_user_id,
        is_public=match_db.is_public,
        max_players=match_db.max_players,
        players_by_id=players_by_id,
        started=match_db.started,
        game_map=game_map,
        status=match_db.status,
        seed=match_db.seed,
        started_at=match_db.started_at,
        ended_at=match_db.ended_at,
        monster_instances_by_id=monster_instances_by_id,
        score_committed=match_db.score_committed,
        is_saved=match_db.is_saved,
        saved_at=match_db.saved_at
    )

    match.end_reason = match_db.end_reason

    match.reload_match()
    
    reloaded_match_db = update_match_reload_state(db, match_id)
    if reloaded_match_db is None:
        raise HTTPException(status_code=400, detail="le match n'a pas pu être reload en db")
    
    loaded_match = game_server.load_match(match)
    if loaded_match is None:
        raise HTTPException(status_code=400, detail="le match est déjà chargé en mémoire")
    
    game_server.set_active_match_for_user(user_db.user_id, match_id)
    
    await emit_public_matches_state()
    
    return match.match_info()