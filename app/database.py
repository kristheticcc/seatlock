# Imports

import os
import psycopg
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

# Reusable function to get database access
def get_connection():
    # Establish connection to PostgreSQL
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )