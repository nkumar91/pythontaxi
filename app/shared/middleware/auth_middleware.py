from fastapi import Request
from fastapi.responses import JSONResponse
from app.shared.utils.response import ApiResponse
from fastapi import HTTPException
from jose import jwt, JWTError
from app.config.env import settings
async def user_auth(request: Request, call_next):
    """
    Middleware to authenticate user based on access token.
    """
    # Get the access token from the request headers
    access_token = request.headers.get("Authorization")
    if not access_token or not access_token.startswith("Bearer "):
        raise HTTPException(401, "Access token missing")
    
    token = access_token.replace("Bearer ", "")
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        type = payload.get("type")
        print("Decoded JWT payload:", payload)
        print("User ID from token:", payload.get("id"))
        print("Token expiry:", payload.get("exp"))
        print("Token type:", type)
        if type != "access":
            raise HTTPException(401, "Invalid token type")
        request.state.user = payload
        return await call_next(request)
    except JWTError:
        raise HTTPException(401, "Invalid access token")

