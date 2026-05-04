from backend.app.db.models import UserDb, UserSessionDb, GameMapDb, MonsterTypeDb

#AUTH
def get_user_by_id(db, user_id):
    return db.get(UserDb, user_id)

def create_user(db, user_id, username):
    user_db = UserDb(
        user_id=user_id,
        username=username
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