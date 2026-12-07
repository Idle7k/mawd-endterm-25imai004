# 401:authentication is missing or invalid ie unauthorised attempt. and 403: the authenticated user lacks permission.

import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

SECRET_KEY = os.getenv("JWT_SECRET")
if not SECRET_KEY:
    raise RuntimeError("Set JWT_SECRET before using B7")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "79")
)

users = {}
bearer = HTTPBearer()

def create_token(username,role):
    expiry = datetime.now(timezone.utc) + timedelta(minutes =ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub": username,
        "role": role,
        "exp" : expiry
    }

    token = jwt.encode(
        payload,SECRET_KEY,algorithm=ALGORITHM
    )

    return token



def get_current_user(token: HTTPAuthorizationCredentials = Depends(bearer)):
    cred_error = HTTPException(status_code=401, detail="Invalid or expired token",
                               headers={"WWW-Authenticate": "Bearer"})
    try:

        payload = jwt.decode(token.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["exp"]},
        )

        username = payload.get("sub")

        role = payload.get("role")

        if not username or not role:
            raise cred_error

    except jwt.InvalidTokenError:
        raise cred_error

    user = users.get(username)

    if user is None:
        raise cred_error
    
    if user["role"] != role:
        raise cred_error

    return {"username": username,"role": user["role"]}

def admin_only(
    current_user: dict = Depends(get_current_user)
):

    if current_user["role"] != "admin":

        raise HTTPException(status_code=403,detail="Admin access required")

    return current_user


