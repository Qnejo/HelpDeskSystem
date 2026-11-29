from fastapi import Request


def flash(request: Request, message: str, category: str = "info"):
    request.session.setdefault("_flashes", []).append(
        {"message": message, "category": category}
    )


def get_flashed_messages(request: Request):
    return request.session.pop("_flashes", [])
