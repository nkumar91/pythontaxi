from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession,async_sessionmaker
from app.config.env import settings
from collections.abc import AsyncGenerator
from sqlalchemy.orm import declarative_base
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

# Database URL construction
# DATABASE_URL = (
#     f"postgresql+asyncpg://{settings.DB_USER}:{settings.DB_PASSWORD}"
#     f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
# )

DATABASE_URL = settings.DATABASE_URL

# Create the async engine with connection pooling and pre-ping enabled
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    pool_size=20,
    max_overflow=10,
    pool_timeout=5,
    pool_recycle=1800,
    pool_pre_ping=True,
)
# Create the async session maker
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)
# Create the declarative base for models
Base = declarative_base()

# Function to check database connection
async def check_db_connection() -> bool:
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
        print("✅ Database connected")
        return True
    except SQLAlchemyError as e:
        print(f"❌ Database connection failed: {e}")
        return False
    
# Dependency to get an async database session
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session