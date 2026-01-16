from pydantic import BaseModel

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str  # Добавляем роль в схему токена