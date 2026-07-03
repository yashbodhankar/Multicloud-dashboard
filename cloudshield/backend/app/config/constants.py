API_V1_PREFIX = "/v1"

ROLE_ADMIN = "admin"
ROLE_SECURITY_ANALYST = "security_analyst"
ROLE_VIEWER = "viewer"

ALLOWED_ROLES = (ROLE_ADMIN, ROLE_SECURITY_ANALYST, ROLE_VIEWER)

PUBLIC_PATHS = {
    "/docs",
    "/redoc",
    "/api/openapi.json",
    "/api/v1/health",
    "/api/v1/auth/register",
    "/api/v1/auth/login",
    "/api/v1/auth/refresh",
    "/api/v1/auth/logout",
    "/api/v1/auth/password-reset/request",
    "/api/v1/auth/password-reset/confirm",
    "/api/v1/auth/email-verification",
}
