from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from threading import RLock


@dataclass
class User:
    user_id: str
    username: str
    password: str
    email: str
    age: int
    display_name: str
    role: str


SEED_USERS = {
    "alice": User(
        user_id="u-alice",
        username="alice",
        password="alice123",
        email="alice@example.com",
        age=27,
        display_name="Alice Aronson",
        role="USER",
    ),
    "bob": User(
        user_id="u-bob",
        username="bob",
        password="bob123",
        email="bob@example.com",
        age=34,
        display_name="Bob Bryant",
        role="USER",
    ),
    "admin": User(
        user_id="u-admin",
        username="admin",
        password="admin123",
        email="admin@example.com",
        age=41,
        display_name="Admin Operator",
        role="ADMIN",
    ),
}


class InMemoryStore:
    def __init__(self) -> None:
        self._lock = RLock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            # keyed by user_id, indexed by username for login
            self.users: dict[str, User] = {u.user_id: deepcopy(u) for u in SEED_USERS.values()}
            self._username_index: dict[str, str] = {u.username: u.user_id for u in self.users.values()}
            self._user_counter = 100

    def get_by_username(self, username: str) -> User | None:
        user_id = self._username_index.get(username)
        if user_id is None:
            return None
        return self.users.get(user_id)

    def get_by_id(self, user_id: str) -> User | None:
        return self.users.get(user_id)

    def create_user(self, *, username: str, password: str, email: str, age: int, display_name: str, role: str) -> User:
        with self._lock:
            if username in self._username_index:
                raise ValueError("username already exists")
            self._user_counter += 1
            user_id = f"u-{self._user_counter}"
            user = User(
                user_id=user_id,
                username=username,
                password=password,
                email=email,
                age=age,
                display_name=display_name,
                role=role,
            )
            self.users[user_id] = user
            self._username_index[username] = user_id
            return user


_STORE = InMemoryStore()


def get_store() -> InMemoryStore:
    return _STORE
