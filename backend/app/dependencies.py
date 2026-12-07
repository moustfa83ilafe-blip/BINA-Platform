from uuid import UUID
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired access token", headers={"WWW-Authenticate": "Bearer"})
    try:
        claims = decode_access_token(token)
        user_id, org_id = UUID(claims["sub"]), UUID(claims["org"])
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        raise error
    user = db.query(User).filter(User.id == user_id, User.organization_id == org_id, User.is_active.is_(True)).first()
    if user is None:
        raise error
    db.info["organization_id"] = org_id
    db.info["user_id"] = user.id
    db.info["user_role"] = user.role
    return user

def require_roles(*roles: str):
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to perform this action")
        return user
    return checker
