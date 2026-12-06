from starlette.responses import Response

from app.core.config import settings


def set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    secure = settings.COOKIE_SECURE
    response.set_cookie("access_token", access_token, httponly=True, samesite="lax",
                        secure=secure, max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)
    response.set_cookie("refresh_token", refresh_token, httponly=True, samesite="lax",
                        secure=secure, max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
                        path="/auth")

def delete_auth_cookies(response) -> None:
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/auth")
    response.delete_cookie("refresh_token", path="/")