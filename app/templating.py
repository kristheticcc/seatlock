from pathlib import Path
from fastapi.templating import Jinja2Templates
from datetime import datetime
from decimal import Decimal

BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(directory = BASE_DIR / 'templates')

def format_dt(value):
    if not isinstance(value, datetime):
        return value
    return value.strftime('%a, %b %d, %Y at %I:%M %p').replace(' 0', ' ')

def format_money(value):
    return f'${Decimal(value):,.2f}'

templates.env.filters['dt'] = format_dt
templates.env.filters['money'] = format_money