from typing import Any

from fastapi import APIRouter, Body, Depends, HTTPException

from formhub.auth import require_admin, require_auth
from formhub.models import User, get_store
from formhub.schemas import UserCreate

router = APIRouter()

# Fields a PATCH is allowed to touch. role/password/user_id are managed
# elsewhere; everything else flows through this list.
PATCHABLE_FIELDS = {"username", "email", "age", "display_name"}


def _serialize(user: User) -> dict:
    return {
        "user_id": user.user_id,
        "username": user.username,
        "email": user.email,
        "age": user.age,
        "display_name": user.display_name,
        "role": user.role,
    }


@router.post("/users", status_code=201)
def create_user(payload: UserCreate, _: User = Depends(require_admin), store=Depends(get_store)):
    try:
        user = store.create_user(
            username=payload.username,
            password=payload.password,
            email=payload.email,
            age=payload.age,
            display_name=payload.display_name,
            role=payload.role,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return _serialize(user)


@router.get("/users/me")
def get_me(user: User = Depends(require_auth)):
    return _serialize(user)


@router.get("/users/{user_id}")
def get_user(user_id: str, caller: User = Depends(require_auth), store=Depends(get_store)):
    if caller.user_id != user_id and caller.role != "ADMIN":
        raise HTTPException(status_code=403, detail="forbidden")
    user = store.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user not found")
    return _serialize(user)


@router.patch("/users/me")
def patch_me(
    payload: dict[str, Any] = Body(...),
    user: User = Depends(require_auth),
):
    # apply allowed-field updates straight onto the user record
    for key, value in payload.items():
        if key in PATCHABLE_FIELDS:
            setattr(user, key, value)
    return _serialize(user)


@router.patch("/users/{user_id}")
def patch_user(
    user_id: str,
    payload: dict[str, Any] = Body(...),
    _: User = Depends(require_admin),
    store=Depends(get_store),
):
    target = store.get_by_id(user_id)
    if not target:
        raise HTTPException(status_code=404, detail="user not found")
    for key, value in payload.items():
        if key in PATCHABLE_FIELDS:
            setattr(target, key, value)
    return _serialize(target)
