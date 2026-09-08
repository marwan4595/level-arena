from backend.app.core.game_server import GameServer

# instance unique, partagee par main.py et tous les routers (evite l'import circulaire
# et garantit que tout le monde lit/ecrit le meme etat de matchs en memoire)
game_server = GameServer()
