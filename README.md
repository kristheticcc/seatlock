# SeatLock - Transactional Seat Reservation System

### Project Overview
SeatLock is a database-driven seat reservation system developed for CS 157A at San José State University. The application allows users to browse events, view scheduled performances, check seat availability, create reservations, and cancel existing reservations.
The system uses database transactions to prevent any double-booking and maintain data consistency. It also implements views, triggers, and relational constraints.

### Team Members
- Krish Makwana
- Dylan Sunico
- Marko Sanchez

### Technology Stack
- Python
- PostgreSQL
- Psycopg 3
- FastAPI
- Jinja2
- HTML, CSS, and JavaScript
- uv (Python package and environment manager)

### Prerequisites
Make sure the following is installed:
- Python 3.12 or compatible version
- PostgreSQL
- pgAdmin or another PostgreSQL client
- uv
- Git

### Installation and Setup
1. **Clone the Repository**

    `git clone https://github.com/kristheticcc/seatlock`

    `cd seatlock`


2. **Install Dependencies**

    `uv sync`

    This installs the required Python dependencies specified in pyproject.toml.


3. **Create the Database**
- Open pgAdmin and create a PostgreSQL database named seatlock.
- Open the Query Tool for newly created database and execute the following SQL files from the db/ directory in order:
   1. schema.sql - To create the database tables and constraints.
   2. seed.sql - To populate the database with sample data.
   3. triggers.sql - To create the reservation audit trigger.
   4. views.sql - To create the reservation totals view.
   5. indexes.sql - To create database indexes.

In order to reset an existing seatlock database (this will remove tables and their data), execute reset.sql, and then run the scripts above. 

4. **Configure the Database connection**
Create a .env file in the project root using .env.example as referencce.
Put in your own PostgreSQL credentials, including database name, username, password, host, and port for database configuration.
The default database name is seatlock, the host is localhost, and PostgreSQL port is 5432.

5. **Run the application**

    `uv run uvicorn main:app --reload`

Open the application in a web browser (Link will show in terminal output).

### Project Structure
'''
seatlock/
|
|-- app/
|   |-- routers/            #Route Handlers and API Endpoints
|   |-- static/css/         #CSS and JavaScript Files
|   |-- templates/          #Jinja2 HTML templates
|   |-- __init__.py         #Marks app as a Python Package
|   |-- database.py         #Database Connection
|   |-- errors.py           #Error Handling
|   |-- queries.oy          #SQL Queries and CRUD operations
|   |-- reservations.py     #Reservation Transaction Logic
|   |__ templating.py       #Template Rendering Configuration and Helpers
|
|-- db/
|   |-- indexes.sql         #Database Indexes
|   |-- reset.sql           #Drops existing tables
|   |-- schema.sql          #Table Schemas and Constraints
|   |-- seed.sql            #Sample Data
|   |-- triggers.sql        #Database Triggers
|   |__ views.sql           #Database Views
|
|-- .env.example            #Example Database Configuration
|-- .gitignore              #Files excluded from Git
|-- .python-version         #Pinned Python version
|-- LICENSE                 #Project License
|-- README.md               #Project Description
|-- main.py                 #FastAPI Application Entry Point
|-- pyproject.toml          #Project Dependencies
|-- test_backend.py         #Backend Functionality Tests
|__ test_rollback.py        #Transaction Rollback Test
'''

### Key Features
- Browse events and scheduled performances.
- View available seats.
- Create single-seat and multi-seat reservations.
- View reservation history.
- Cancel reservations and restore seat availability.
- Delete events which do not have performances.
- Prevent double-booking (using SERIALIZABLE transaction isolation).
- Maintain transaction atomicity using automatic commit and rollback.
- Track reservation status changes using a trigger.
- Calculate the reservation totals using a view.

### Testing
- The application was tested through web interface, PostgreSQL queries, and Python scripts.

- Automatic rollback transaction can be tested using:
    `uv run python test_rollback.py`

- The test will intentionally cause a violation of a database constraint, and verify that the incomplete reservation is rolled back.

### Course Information
- CS 157A- Intro to Database Management Systems
- San José State University
- Fall 2026

