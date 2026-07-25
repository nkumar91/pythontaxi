from fastapi import FastAPI
from app.routes.api import router as main_router
from app.config.db import Base, check_db_connection, engine
from app.shared.middleware.rate_limit import _rate_limit_exceeded_handle

app = FastAPI(
    title="Rooms In Delhi",
    swagger_ui_parameters={"defaultModelsExpandDepth": -1},
    # docs_url=None, # this code is diabled in production
    # redoc_url=None, # this code is disabled in production
    version="1.0.0",
    openapi_url="/api/v1/openapi.json",
)
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await check_db_connection()
        await conn.run_sync(Base.metadata.create_all)

_rate_limit_exceeded_handle(app)
app.include_router(main_router, prefix="/api/v1")
