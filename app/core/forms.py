from fastapi import Request
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError


# dict to object
class FormView:
    def __init__(self, d: dict):
        self.__dict__.update(d)


# pydantic errors to {field: message}
def form_errors(e: ValidationError):
    return {err["loc"][0]: err["msg"] for err in e.errors()}


async def parse_form(request: Request, checkboxes: tuple[str, ...] = ()) -> dict:
    form = await request.form()
    data = dict(form)
    for cb in checkboxes:
        data[cb] = cb in form
    return data


# render form with errors
def render_form_error(
        request: Request,
        templates: Jinja2Templates,
        template: str,
        user,
        form_dict: dict,
        errors: dict,
        status_code: int = 400,
        **extra,
):
    ctx = {
        "request": request,
        "authed_user": user,
        "form": FormView(form_dict),
        "errors": errors,
    }
    ctx.update(extra)
    return templates.TemplateResponse(request, template, ctx, status_code=status_code)
