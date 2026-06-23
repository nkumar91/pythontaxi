from jose import jwt
from datetime import  datetime, timedelta,timezone
from app.config.env import settings
from app.shared.utils.response import TokenPayload
jwt_secret = settings.SECRET_KEY
jwt_algorithm = settings.ALGORITHM
#ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
async  def generate_token(payload:TokenPayload)->str:
    payload_dict = {
        "email": payload.email,
        "id":payload.id,
        "type":payload.type,
        "exp":datetime.now(timezone.utc) + timedelta(minutes=payload.minutes)
        }
    return jwt.encode(
        payload_dict, 
        jwt_secret, 
        algorithm=jwt_algorithm
    )
    # retuern user and jwt