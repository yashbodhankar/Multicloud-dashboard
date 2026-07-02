from pydantic import BaseModel


class TokenPayload(BaseModel):
    sub: str
    role: str


class CurrentUser(BaseModel):
    subject: str
    role: str
