from fastapi import FastAPI, Request
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.templating import templates


class UserNotSelected(Exception):
    """A page needs a selected user and the session doesn't have a valid one."""


TITLES = {
    403: 'Not allowed',
    404: 'Not found',
    409: 'Conflict',
    422: 'Invalid request',
    500: 'Something went wrong',
}


def _is_api(request: Request) -> bool:
    return request.url.path.startswith('/api')


def _error_page(request: Request, status_code: int, message: str):
    session = request.scope.get('session') or {}
    user = None
    if session.get('user_id'):
        user = {'user_id': session['user_id'], 'full_name': session.get('user_name', 'User')}
    return templates.TemplateResponse(
        request=request,
        name='error.html',
        context={
            'user': user,
            'flashes': [],
            'status_code': status_code,
            'title': TITLES.get(status_code, 'Error'),
            'message': message,
        },
        status_code=status_code,
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(UserNotSelected)
    async def user_not_selected(request: Request, exc: UserNotSelected):
        request.session['flash'] = [{'kind': 'info', 'text': 'Choose a user to continue.'}]
        return RedirectResponse('/', status_code=303)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException):
        if _is_api(request):
            return await http_exception_handler(request, exc)
        return _error_page(request, exc.status_code, str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        if _is_api(request):
            return await request_validation_exception_handler(request, exc)
        return _error_page(request, 422, 'That request was not valid. Check the link or form and try again.')

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception):
        if _is_api(request):
            return JSONResponse({'detail': 'Internal server error'}, status_code=500)
        return _error_page(request, 500, 'Something went wrong on our side. Please try again.')