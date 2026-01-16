from dataclasses import dataclass

@dataclass
class UserCreateDTO:
    username: str
    password: str
    role: str

@dataclass
class UserReadDTO:
    id: int
    username: str
    role: str