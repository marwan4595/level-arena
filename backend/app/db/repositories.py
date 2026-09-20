from backend.app.config import DEFAULT_PLAYERS_HP, DEFAULT_SPAWN_X, DEFAULT_SPAWN_Y, MAX_PLAYERS_PER_MATCH
from backend.app.db.models import UserDb, UserSessionDb, GameMapDb, MonsterTypeDb, MatchDb, MatchPlayerDb, MonsterInstanceDb

#AUTH
def get_user_by_id(db, user_id):
    return db.get(UserDb, user_id)

def create_user(db, user_id, username, password_hash):
    user_db = UserDb(
        user_id=user_id,
        username=username,
        password_hash=password_hash
        )
    db.add(user_db)
    db.commit()
    db.refresh(user_db)
    
    return user_db

def get_session_by_token(db, token):
    return db.get(UserSessionDb, token)

def create_user_session(db, token, user_id):
    user_session = UserSessionDb(
        token=token,
        user_id=user_id
    )
    
    db.add(user_session)
    db.commit()
    db.refresh(user_session)
    
    return user_session

def delete_session(db, token):
    user_session = get_session_by_token(db, token)
    if user_session:
        db.delete(user_session)
        db.commit()
        return True
    return False

def get_user_by_token(db, token):
    user_session = get_session_by_token(db, token)
    if user_session is None:
        return None
    return get_user_by_id(db, user_session.user_id)
########################################################################

#MAP

def get_map_by_id(db, map_id):
    return db.get(GameMapDb, map_id)

def list_game_maps(db):
    return db.query(GameMapDb).all()

def create_game_map(
    db,
    map_id,
    name,
    tmx_path=None,
    creator_user_id=None,
    is_public=True,
    width=None,
    height=None,
    map_data=None,
):
    game_map = GameMapDb(
        map_id=map_id,
        name=name,
        tmx_path=tmx_path,
        creator_user_id=creator_user_id,
        is_public=is_public,
        width=width,
        height=height,
        map_data=map_data
        )
    
    db.add(game_map)
    db.commit()
    db.refresh(game_map)

    return game_map

def update_game_map_layout(db, map_id, width, height, map_data):
    game_map = db.query(GameMapDb).filter(GameMapDb.map_id == map_id).first()
    if game_map is None:
        return None

    game_map.width = width
    game_map.height = height
    game_map.map_data = map_data

    db.commit()
    db.refresh(game_map)

    return game_map
##########################################################################

# MONSTER_TYPE

def get_monster_type_by_id(db, monster_type_id):
    return db.get(MonsterTypeDb, monster_type_id)

def list_monster_type_dbs(db):
    return db.query(MonsterTypeDb).all()

def create_monster_type_db(
    db,
    monster_type_id,
    name,
    base_hp,
    base_damage,
    speed,
    score_value
):
    monster_type = MonsterTypeDb(
        monster_type_id=monster_type_id,
        name=name,
        base_hp=base_hp,
        base_damage=base_damage,
        speed=speed,
        score_value=score_value
    )
    
    db.add(monster_type)
    db.commit()
    db.refresh(monster_type)
    
    return monster_type   

#############################################################################  

# MATCH

def get_match_db_by_id(db, match_id):
    return db.get(MatchDb, match_id)

def create_match_db(
    db,
    match_id,
    owner_user_id,
    seed,
    is_public=True,
    max_players=MAX_PLAYERS_PER_MATCH,
    map_id=None,
    status="waiting",
    started=False,
    started_at=None,
    ended_at=None,
    end_reason=None,
    is_saved=False,
    saved_at=None,
    score_committed=False
):
    match_db = MatchDb(
        match_id=match_id,
        owner_user_id=owner_user_id,
        map_id=map_id,
        is_public=is_public,
        max_players=max_players,
        status=status,
        seed=seed,
        started=started,
        started_at=started_at,
        ended_at=ended_at,
        end_reason=end_reason,
        is_saved=is_saved,
        saved_at=saved_at,
        score_committed=score_committed
    )
    
    db.add(match_db)
    db.commit()
    db.refresh(match_db)
    
    return match_db

def update_match_map_id(db, match_id, map_id):
    match_db = get_match_db_by_id(db, match_id)
    
    if not match_db:
        return None
    match_db.map_id = map_id
    
    db.commit()
    db.refresh(match_db)
    
    return match_db

def update_match_start_state(db, match_id, status, started, started_at):
    match_db = get_match_db_by_id(db, match_id)
    
    if not match_db:
        return None
    
    match_db.status = status
    match_db.started = started
    match_db.started_at = started_at

    db.commit()
    db.refresh(match_db)
    
    return match_db

def update_match_end_state(db, match_id, status, started, ended_at, end_reason, score_committed):
    match_db = get_match_db_by_id(db, match_id)
    
    if not match_db:
        return None
    
    match_db.status = status
    match_db.started = started
    match_db.ended_at = ended_at
    match_db.end_reason = end_reason
    match_db.score_committed = score_committed

    db.commit()
    db.refresh(match_db)
    
    return match_db

def delete_waiting_match_db(db, match_id):
    match_db = get_match_db_by_id(db, match_id)

    if match_db is None:
        return False

    if match_db.status != "waiting":
        return False

    db.query(MonsterInstanceDb).filter(
        MonsterInstanceDb.match_id == match_id
    ).delete(synchronize_session=False)

    db.query(MatchPlayerDb).filter(
        MatchPlayerDb.match_id == match_id
    ).delete(synchronize_session=False)

    db.delete(match_db)
    db.commit()

    return True
###################################################################################################

# MATCH_PLAYER

def create_match_player_db(
    db,
    match_id,
    player_id,
    x=DEFAULT_SPAWN_X,
    y=DEFAULT_SPAWN_Y,
    hp=DEFAULT_PLAYERS_HP,
    score=0,
    is_alive=True
):
    match_player_db = MatchPlayerDb(
        match_id=match_id,
        player_id=player_id,
        x=x,
        y=y,
        hp=hp,
        score=score,
        is_alive=is_alive
    )
    
    db.add(match_player_db)
    db.commit()
    db.refresh(match_player_db)
    
    return match_player_db

def get_match_player_db(db, match_id, player_id):
    return db.get(MatchPlayerDb, (match_id, player_id))

def update_user_score(db, user_id, score):
    user_db = get_user_by_id(db, user_id)
    
    if not user_db:
        return None
    
    user_db.score = score
    
    db.commit()
    db.refresh(user_db)
    
    return user_db

def delete_match_player_db(db, match_id, player_id):
    player = get_match_player_db(db, match_id, player_id)
    
    if player is None:
        return False
    
    db.delete(player)
    db.commit()
    
    return True

###################################################################################

# MONSTER_INSTANCE
    
def get_monster_instance_db_by_id(db, monster_instance_id):
    return db.get(MonsterInstanceDb, monster_instance_id)

def create_monster_instance_db(
    db,
    monster_instance_id,
    match_id,
    monster_type_id,
    x,
    y,
    current_hp,
    current_state,
):
    monster_instance = MonsterInstanceDb(
        monster_instance_id=monster_instance_id,
        match_id=match_id,
        monster_type_id=monster_type_id,
        x=x,
        y=y,
        current_hp=current_hp,
        current_state=current_state,
    )
    
    db.add(monster_instance)
    db.commit()
    db.refresh(monster_instance)
    
    return monster_instance


##############################################################################

# SAVE

def update_match_save_state(
    db,
    match_id,
    is_public,
    max_players,
    map_id,
    status,
    seed,
    started,
    started_at,
    ended_at,
    end_reason,
    is_saved,
    saved_at,
    score_committed
):
    match_db = get_match_db_by_id(db, match_id)
    
    if match_db is None:
        return None
    
    match_db.is_public = is_public
    match_db.max_players = max_players
    match_db.map_id = map_id
    match_db.status = status
    match_db.seed = seed
    match_db.started = started
    match_db.started_at = started_at
    match_db.ended_at = ended_at
    match_db.end_reason = end_reason
    match_db.is_saved = is_saved
    match_db.saved_at = saved_at
    match_db.score_committed = score_committed
    
    db.commit()
    db.refresh(match_db)
    
    return match_db

def update_match_player_state(
    db,
    match_id,
    player_id,
    x,
    y,
    hp,
    score,
    is_alive
):
    match_player_db = get_match_player_db(db, match_id, player_id)
    
    if not match_player_db:
        return None
    
    match_player_db.x = x
    match_player_db.y = y
    match_player_db.hp = hp
    match_player_db.score = score
    match_player_db.is_alive = is_alive
    
    db.commit()
    db.refresh(match_player_db)
    
    return match_player_db

def save_monster_instance_state(db, match_id, monster):
    monster_db = db.query(MonsterInstanceDb).filter(
        MonsterInstanceDb.monster_instance_id == monster.monster_instance_id,
        MonsterInstanceDb.match_id == match_id
    ).first()

    if monster_db is None:
        monster_db = MonsterInstanceDb(
            monster_instance_id=monster.monster_instance_id,
            match_id=match_id,
            monster_type_id=monster.monster_type.monster_type_id,
            x=monster.x,
            y=monster.y,
            current_hp=monster.current_hp,
            current_state=monster.current_state.value
        )

        db.add(monster_db)
    else:
        monster_db.x = monster.x
        monster_db.y = monster.y
        monster_db.current_hp = monster.current_hp
        monster_db.current_state = monster.current_state.value
        monster_db.monster_type_id = monster.monster_type.monster_type_id

    db.commit()
    db.refresh(monster_db)

    return monster_db

def update_monster_instance_state(db, match_id, monster_instance_id, x, y, current_hp, current_state):
    monster_instance_db = get_monster_instance_db_by_id(db, monster_instance_id)
    
    if not monster_instance_db:
        return None
    
    if monster_instance_db.match_id != match_id:
        return None
    
    monster_instance_db.x = x
    monster_instance_db.y = y
    monster_instance_db.current_hp = current_hp
    monster_instance_db.current_state = current_state
    
    db.commit()
    db.refresh(monster_instance_db)
    
    return monster_instance_db

def list_saved_match_dbs_by_owner(db, owner_user_id):
    return db.query(MatchDb).filter(
        MatchDb.owner_user_id == owner_user_id,
        MatchDb.is_saved,
        MatchDb.status == "not_finished"
        ).all()
    
def list_match_player_dbs_by_match(db, match_id):
    return db.query(MatchPlayerDb).filter(
        MatchPlayerDb.match_id == match_id
    ).all()
    
def list_monster_instance_dbs_by_match(db, match_id):
    return db.query(MonsterInstanceDb).filter(
        MonsterInstanceDb.match_id == match_id
    ).all()
    
def update_match_reload_state(db, match_id):
    match_db = get_match_db_by_id(db, match_id)

    if not match_db:
        return None
    
    match_db.status = "waiting"
    match_db.started = False
    match_db.is_saved = False
    
    db.commit()
    db.refresh(match_db)
    
    return match_db