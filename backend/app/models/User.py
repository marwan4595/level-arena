class User:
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