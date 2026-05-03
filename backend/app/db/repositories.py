from backend.app.db.models import UserDb, UserSessionDb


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
     