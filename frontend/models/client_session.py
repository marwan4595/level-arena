class ClientSession:
    def __init__(self):
        self.token = None
        self.user = None
        self.active_match = None
        
    def login(self, token, user):
        self.token = token
        self.user = user
        
    def logout(self):
        self.token = None
        self.user = None
        self.active_match = None
        
    def update_active_match(self, active_match):
        self.active_match = active_match
        
    def is_authenticated(self):
        return self.token is not None