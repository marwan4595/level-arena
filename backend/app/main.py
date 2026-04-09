import FastAPI
from backend.app.core.game_server import GameServer

app = FastAPI()

game_server = GameServer()

@app.get("/health")
def test():
    return {"status": "ok"}