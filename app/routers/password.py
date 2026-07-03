from fastapi import APIRouter

from app.core.security import create_access_token, hash_password, verify_password
from app.schemas.password import PasswordHashRequest, PasswordVerifyRequest


router = APIRouter(prefix="/password", tags=["password"])


@router.post("/hash")
def hash_route(payload: PasswordHashRequest):
	return {"hashed_password": hash_password(payload.password)}


@router.post("/verify")
def verify_route(payload: PasswordVerifyRequest):
	return {"valid": verify_password(payload.password, payload.hashed_password)}


@router.post("/token")
def token_route():
	return {"access_token": create_access_token()}