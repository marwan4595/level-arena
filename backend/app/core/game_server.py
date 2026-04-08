from backend.app.models.match import Match

class GameServer:
    def __init__(
        self,
        matches_by_id = None
        ):
        if matches_by_id is None:
            matches_by_id = {}
        
        self.matches_by_id = matches_by_id
        
    def create_match(self, match_id):
        if (match_id in self.matches_by_id):
            return self.matches_by_id[match_id]
        else:
            new_match = Match(match_id)
            self.matches_by_id[match_id] = new_match
            return new_match
        
    def get_match(self, match_id):
        if (match_id in self.matches_by_id):
            return self.matches_by_id[match_id]
        else:
            return None