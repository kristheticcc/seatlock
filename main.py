import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.routers import api, pages
from app.errors import register_error_handlers

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title='Seatlock', version='1.0.0')

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv('SESSION_SECRET', 'dev-only-change-me'),
    same_site='lax',
)

app.mount(
    '/static',
    StaticFiles(directory=BASE_DIR / 'app' / 'static'),
    name='static',
)

register_error_handlers(app)

app.include_router(pages.router)
app.include_router(api.router, prefix='/api', tags=['api'])

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('main:app', host='127.0.0.1', port=8000, reload=True)