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
    
@app.post("/matches/{match_id}")
def create_or_get_match(match_id):
    match = game_server.create_match(match_id)
    return {
        "match_id": match.match_id,
        "max_players": match.max_players,
        "players_count": len(match.players_by_id),
        "started": match.started
        }