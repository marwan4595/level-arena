class User:
    """
    Identite globale d'un joueur (compte, score cumule sur toutes les parties).
    Distinct de MatchPlayer : User existe independamment de toute partie en cours.
    """
    def __init__(
        self,
        user_id,
        username,
        score = 0
    ):
        self.user_id = user_id
        self.username = username
        self.score = score

    def user_info(self):
        return {
            "user_id": self.user_id,
            "username": self.username,
            "score": self.score
        }
