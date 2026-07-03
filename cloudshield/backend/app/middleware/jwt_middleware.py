from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.auth.jwt import TokenError, decode_access_token
from app.config.settings import settings


class JWTMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, public_paths: set[str]):
        super().__init__(app)
        self.public_paths = public_paths

    async def dispatch(self, request: Request, call_next) -> Response:
        path = request.url.path
        if path in self.public_paths or path.startswith("/docs") or path.startswith("/redoc"):
            return await call_next(request)

        if not path.startswith(f"{settings.api_prefix}/"):
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(status_code=401, content={"detail": "Missing bearer token"})

        token = auth_header.split(" ", maxsplit=1)[1]
        try:
            payload = decode_access_token(token)
        except TokenError:
            return JSONResponse(status_code=401, content={"detail": "Invalid token"})

        if payload.token_type != "access":
            return JSONResponse(status_code=401, content={"detail": "Invalid token type"})

        request.state.user = {
            "user_id": payload.sub,
            "email": payload.email,
            "role": payload.role,
            "token_type": payload.token_type,
        }
        return await call_next(request)
