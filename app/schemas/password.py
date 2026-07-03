from pydantic import BaseModel


class PasswordHashRequest(BaseModel):
    password: str


class PasswordVerifyRequest(BaseModel):
    password: str
    hashed_password: str


class PasswordHashResponse(BaseModel):
    hashed_password: str


class PasswordVerifyResponse(BaseModel):
    valid: bool


class TokenResponse(BaseModel):
    access_token: str