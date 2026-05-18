from fastapi import APIRouter, Depends
from pydantic import BaseModel

from formhub.auth import login
from formhub.models import get_store

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/auth/login")
def login_route(payload: LoginRequest, store=Depends(get_store)):
    return login(payload.username, payload.password, store)
