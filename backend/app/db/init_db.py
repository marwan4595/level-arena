from backend.app.db.database import Base, engine
from backend.app.db import models


def init_db():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()