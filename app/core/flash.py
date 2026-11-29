from fastapi import Request
from fastapi.responses import RedirectResponse


def flash(request: Request, message: str, category: str = "info"):
    request.session.setdefault("_flashes", []).append(
        {"message": message, "category": category}
    )


def get_flashed_messages(request: Request):
    return request.session.pop("_flashes", [])


def redirect_with_flash(request: Request, url: str, message: str, category: str = "success"):
    flash(request, message, category)
    return RedirectResponse(url, status_code=303)
