from fastapi import APIRouter, Request, Depends

from app.core.templates import templates
from app.dependencies import require_authorization
from app.models import User

router = APIRouter()


@router.get("/dashboard")
async def dashboard(request: Request, authed_user: User = Depends(require_authorization)):
    return templates.TemplateResponse(
        request, "dashboard/index.html", {"authed_user": authed_user, "active_page": "dashboard"})
