from app.shared.utils.jwt_token import generate_token
from app.shared.utils.response import TokenPayload
from sqlalchemy.ext.asyncio import AsyncSession as Session
from app.modules.auth.auth_schema import UserCreate,UserLogin
from app.modules.auth.auth_model import User
from sqlalchemy import select, update
from fastapi import HTTPException,status
from sqlalchemy.exc import SQLAlchemyError
from app.shared.utils.utils import hash_password,verify_password
from app.shared.utils.logger import logger

async def login_service(db:Session,login_details:UserLogin):
     user_exists = await db.scalar(
          select(User).where(User.email == login_details.email)
     )
     if(not user_exists):
          raise HTTPException(
              status_code=status.HTTP_401_UNAUTHORIZED,
              detail="Invalid email or password"
          )
     if(not verify_password(login_details.password,user_exists.password)):
          raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid password"
                    )
     payload = TokenPayload(
          email=user_exists.email,
          id=user_exists.id,
          type="access",
          minutes=30
     )
     access_token = await generate_token(payload)
     refresh_payload = TokenPayload(
          email=user_exists.email,
          id=user_exists.id,
          type="refresh",
          minutes=60*24*7
     )
     refresh_token = await generate_token(refresh_payload)
     user_exists.remember_token = refresh_token
     await db.commit()
     await db.refresh(user_exists)
     return access_token, refresh_token,user_exists




async def signup_service(db:Session,user_details:UserCreate):
    # Simulate some async operation, e.g., database query or external API call
    try:
        email_exists = await db.scalar(select(User).where(User.email == user_details.email))
        if(email_exists):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already exists"
            )
        mobile_exists = await db.scalar(
        select(User).where(User.mobile == user_details.mobile)
           )
        if mobile_exists:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Mobile already exists"
            )
       
        new_user = User(
            name = user_details.name,
            email = user_details.email,
            mobile = user_details.mobile,
            password = hash_password(user_details.password)
        )
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        return new_user
    except SQLAlchemyError as e:
            logger.exception("Signup failed")
            await db.rollback()
            raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Internal server error"
                )
    