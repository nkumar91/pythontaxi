from http.client import HTTPException
from app.shared.utils.jwt_token import generate_token
from fastapi import APIRouter,Depends,Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.auth.auth_schema import UserCreate,UserResponse,UserLogin
from app.config.db import get_db
from app.modules.auth.auth_service import (
    signup_service,
    login_service
)
from fastapi.responses import JSONResponse
from app.shared.utils.response import ApiResponse, TokenPayload
from app.shared.middleware.rate_limit import limiter
from app.shared.middleware.auth_middleware import user_auth
from app.config.env import settings
from jose import jwt, JWTError


auth = APIRouter()
@auth.post("/login")
@limiter.limit("10/minute")
async def login(
    request:Request,
    user_details:UserLogin,
    db:AsyncSession=Depends(get_db)
):
    user_details_data = await login_service(db=db,login_details=user_details)
    access_token, refresh_token, user = user_details_data
    
    return JSONResponse(
        status_code=200,
        content=ApiResponse(
            success=True,
            message="Login successful",
            access_token=access_token,
            refresh_token=refresh_token,
            data=UserResponse.model_validate(user).model_dump()
        ).model_dump(exclude_none=True)
    )



@auth.post("/register",response_model=ApiResponse[UserResponse])
@limiter.limit("10/minute")
async def signup(
    request: Request,
    users:UserCreate,
    db:AsyncSession=Depends(get_db)
    ):
    userInfo = await signup_service(
        user_details=users,
        db=db
        )
    return JSONResponse(
            status_code=201,
            content=ApiResponse(
                success=True,
                message="Sign up successfully",
                data=UserResponse.model_validate(userInfo).model_dump()
            ).model_dump(exclude_none=True)
        )


@auth.post("/refresh" ,dependencies=[Depends(user_auth)])
@limiter.limit("10/minute")
async def refresh_token(
    request:Request,
):
    refresh_token = request.headers.get("Authorization")
    if not refresh_token:
        return JSONResponse(
            status_code=401,
            content=ApiResponse(
                success=False,
                message="Refresh token is missing"
            ).model_dump(exclude_none=True)
        )
    token = refresh_token.replace("Bearer ", "")
    try:
        payload_decode = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload_decode.get("type") != "refresh":
            raise HTTPException(401, "Invalid token type")
    except JWTError:
            raise HTTPException(401, "Invalid refresh token")
    user_payload = request.state.user
    payload = TokenPayload(
              email=user_payload.email,
              id=user_payload.id,
              type="access",
              minutes=30
         )

    access_token = await generate_token(payload)
    return JSONResponse(
        status_code=200,
        content=ApiResponse(
            success=True,
            message="Access token refreshed successfully",
            access_token=access_token
        ).model_dump(exclude_none=True)
    )