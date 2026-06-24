from fastapi import APIRouter,Depends,Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.auth.auth_schema import UserCreate,UserResponse,UserLogin
from app.config.db import get_db
from app.modules.auth.auth_service import (
    signup_service,
    login_service
)
from fastapi.responses import JSONResponse
from app.shared.utils.response import ApiResponse
from app.shared.middleware.rate_limit import limiter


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



@auth.post("/signup",response_model=ApiResponse[UserResponse])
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


# @auth.post("/refresh-token")
# @limiter.limit("10/minute")
# async def refresh_token(
#     request:Request,
#     db:AsyncSession=Depends(get_db)
# ):
#     refresh_token = request.headers.get("Authorization")
#     if not refresh_token:
#         return JSONResponse(
#             status_code=401,
#             content=ApiResponse(
#                 success=False,
#                 message="Refresh token is missing"
#             ).model_dump(exclude_none=True)
#         )
#     new_access_token = await login_service.refresh_access_token(db=db,refresh_token=refresh_token)
#     return JSONResponse(
#         status_code=200,
#         content=ApiResponse(
#             success=True,
#             message="Access token refreshed successfully",
#             access_token=new_access_token
#         ).model_dump(exclude_none=True)
#     )