from fastapi import Header, HTTPException

from formhub.models import User, get_store


def login(username: str, password: str, store) -> dict:
    user = store.get_by_username(username)
    if not user or user.password != password:
        raise HTTPException(status_code=401, detail="bad credentials")
    return {"token": f"tok-{username}", "role": user.role, "user_id": user.user_id}


def get_current_user(token: str) -> User:
    if not token.startswith("tok-"):
        raise HTTPException(status_code=401, detail="invalid token")
    username = token[4:]
    user = get_store().get_by_username(username)
    if not user:
        raise HTTPException(status_code=401, detail="invalid token")
    return user


def require_auth(authorization: str | None = Header(default=None)) -> User:
    if not authorization:
        raise HTTPException(status_code=401, detail="missing authorization")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="invalid authorization header")
    return get_current_user(token)


def require_admin(authorization: str | None = Header(default=None)) -> User:
    user = require_auth(authorization)
    if user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="admin only")
    return user
