from fastapi import APIRouter
from app.modules.auth.auth_controller import auth

router = APIRouter()
router.include_router(
    auth, 
    prefix="/auth", 
    tags=["Auth"]
)