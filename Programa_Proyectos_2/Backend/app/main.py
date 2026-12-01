from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.gzip import GZipMiddleware

from app.api.routes import (
    bootstrap,
    clients,
    drivers,
    health,
    notifications,
    orders,
    parameters,
    routes,
    sustainability,
    traffic,
    vehicles,
)
from app.core.config import settings
from app.core.security import authentication_connections, get_current_user


@asynccontextmanager
async def lifespan(_app):
    async with authentication_connections():
        yield


app = FastAPI(title=settings.APP_NAME, debug=False, lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=1000, compresslevel=5)


@app.exception_handler(RequestValidationError)
async def invalid_request(_request, exc):
    # Validation errors must not echo submitted passwords or entire request bodies.
    return JSONResponse(
        status_code=422,
        content={
            "detail": [
                {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
                for error in exc.errors()
            ]
        },
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"
    return response


app.include_router(health.router)
for module in (
    bootstrap,
    vehicles,
    drivers,
    clients,
    orders,
    parameters,
    routes,
    sustainability,
    traffic,
    notifications,
):
    app.include_router(module.router, dependencies=[Depends(get_current_user)])
