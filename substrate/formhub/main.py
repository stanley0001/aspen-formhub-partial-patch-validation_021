from fastapi import FastAPI

from formhub.routes.auth import router as auth_router
from formhub.routes.users import router as users_router


def create_app() -> FastAPI:
    app = FastAPI(title="formhub")
    app.include_router(auth_router)
    app.include_router(users_router)
    return app


app = create_app()
