import hashlib
import hmac
import base64
import json
import time
from os import environ

from fastapi import Header, HTTPException, status, Depends
from connection import SessionLocal
from models import User

SECRET_KEY = environ.get("SECRET_KEY", "mysecretkey")

def get_password_hash(password: str) -> str:
    salt = "static_salt"
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return get_password_hash(plain_password) == hashed_password

def create_jwt_token(payload: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    payload["exp"] = int(time.time()) + 3600

    def b64_encode(data: str) -> str:
        return base64.urlsafe_b64encode(data.encode("utf-8")).decode("utf-8").rstrip("=")

    header_json = json.dumps(header, separators=(",", ":"), sort_keys=True)
    payload_json = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    header_enc = b64_encode(header_json)
    payload_enc = b64_encode(payload_json)
    signing_input = f"{header_enc}.{payload_enc}"

    signature = hmac.new(
        SECRET_KEY.encode("utf-8"),
        msg=signing_input.encode("utf-8"),
        digestmod=hashlib.sha256
    ).digest()

    signature_enc = base64.urlsafe_b64encode(signature).decode("utf-8").rstrip("=")
    jwt_token = f"{signing_input}.{signature_enc}"
    return jwt_token

def verify_jwt_token(token: str) -> bool:
    try:
        header_enc, payload_enc, signature_enc = token.split(".")
        signing_input = f"{header_enc}.{payload_enc}"
        expected_signature = hmac.new(
            SECRET_KEY.encode("utf-8"),
            msg=signing_input.encode("utf-8"),
            digestmod=hashlib.sha256
        ).digest()
        expected_signature_enc = base64.urlsafe_b64encode(expected_signature).decode("utf-8").rstrip("=")

        if not hmac.compare_digest(expected_signature_enc, signature_enc):
            return False
        padding = "=" * (-len(payload_enc) % 4)
        payload_json = base64.urlsafe_b64decode(payload_enc + padding).decode("utf-8")
        payload = json.loads(payload_json)
        if payload.get("exp", 0) < time.time():
            return False

        return True
    except Exception:
        return False

def decode_jwt(token: str) -> dict:
    try:
        _, payload_enc, _ = token.split(".")
        padding = "=" * (-len(payload_enc) % 4)
        payload_bytes = base64.urlsafe_b64decode(payload_enc + padding)
        payload = json.loads(payload_bytes.decode("utf-8"))
        return payload
    except Exception:
        return {}

def get_current_user(
    authorization: str = Header(..., include_in_schema=False)
):
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication header"
        )
    token = authorization[len("Bearer "):]

    if not verify_jwt_token(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    payload = decode_jwt(token)
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    with SessionLocal() as session:
        user = session.get(User, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
    return user