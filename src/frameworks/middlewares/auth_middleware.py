from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from src.adapters.auth.jwt_handler import get_current_user
from src.frameworks.dependencies.database import get_db
from sqlalchemy.orm import Session
from typing import Callable, Awaitable

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        # List of paths that do NOT require authentication
        public_paths = {
            "/", 
            "/health",
            "/docs", 
            "/redoc", 
            "/openapi.json",
            "/token",           # login endpoint
            "/users/register",  # registration
        }

        if request.url.path in public_paths or request.url.path.startswith("/docs"):
            return await call_next(request)

        # For all other paths → try to authenticate
        authorization = request.headers.get("Authorization")
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = authorization.split(" ")[1]

        # We need a db session → get it manually here
        db: Session = next(get_db())  # ← manual usage in middleware

        try:
            current_user = await get_current_user(token=token, db=db)
            # Attach to request.state so endpoints can access it easily
            request.state.current_user = current_user
        except HTTPException as exc:
            raise exc
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
            )
        finally:
            db.close()  # important – manual session

        response = await call_next(request)
        return response