class User:
    def __init__(self, username: str, hashed_password: str, role: str, id: int = None):
        self.id = id
        self.username = username
        self.hashed_password = hashed_password
        self.role = role  # 'admin', 'user', 'anonymous'