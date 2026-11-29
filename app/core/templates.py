from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.core.flash import get_flashed_messages

templates = Jinja2Templates(directory="templates")


def render(request: Request, name: str, user, context: dict | None = None, **kwargs):
    ctx = {
        "request": request,
        "user": user,
        "flashes": get_flashed_messages(request),
    }
    if context:
        ctx.update(context)
    return templates.TemplateResponse(name, ctx, **kwargs)
