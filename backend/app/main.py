from fastapi import FastAPI
from backend.app.core.game_server import GameServer

app = FastAPI()

game_server = GameServer()

@app.get("/health")
def get_health():
    return {
        "status": "ok",
        "matches_count": len(game_server.matches_by_id)
        }