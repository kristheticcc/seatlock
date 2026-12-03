# Imports
from app.database import get_connection

# Function for getting all events
def get_events():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM events;")
            return cur.fetchall()

# Function for retrieving an event given event id
def get_event(event_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                        SELECT * FROM events
                        WHERE event_id = %s;
            """, (event_id,))
            return cur.fetchone()

# Retrieve performances for an event including venue name, city, date and base price
def get_performances(event_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                        SELECT perf_id, venue_name, city, starts_at, base_price FROM performances
                        JOIN venues
                        ON performances.venue_id = venues.venue_id
                        WHERE event_id = %s;
            """, (event_id, ))
            return cur.fetchall()

# Retrieve seats available for a particular performance
def get_available_seats(perf_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                        SELECT s.seat_id, s.section_name, s.row_label, s.seat_number
                        FROM seats AS s
                        JOIN performances as p
                        ON s.venue_id = p.venue_id
                        WHERE p.perf_id = %s
                        AND NOT EXISTS (
                            SELECT 1 FROM reservation_items as ri
                            JOIN reservations as r
                            ON ri.reservation_id = r.reservation_id
                            WHERE ri.seat_id = s.seat_id
                            AND ri.perf_id = p.perf_id
                            AND r.status = 'CONFIRMED'
                        );
            """, (perf_id, ))
            return cur.fetchall()

# Retrieve a user's reservation history, including event, venue, seat details, status and booking price
def get_user_reservations(user_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                        SELECT r.reservation_id, r.created_at, r.status, e.event_name, p.starts_at, 
                        v.venue_name, v.city, s.section_name, s.row_label, s.seat_number,
                        ri.price_at_booking FROM reservations AS r
                        JOIN reservation_items AS ri
                        ON r.reservation_id = ri.reservation_id
                        JOIN seats AS s
                        ON ri.seat_id = s.seat_id
                        JOIN performances AS p
                        ON ri.perf_id = p.perf_id
                        JOIN venues AS v
                        ON p.venue_id = v.venue_id
                        JOIN events AS e
                        ON p.event_id = e.event_id
                        WHERE r.user_id = %s
                        ORDER BY r.created_at DESC;
            """, (user_id, ))
            return cur.fetchall()
        
def get_users():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users;")
            return cur.fetchall()

def delete_event(del_event_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                        DELETE FROM events e
                        WHERE e.event_id = %s
                            AND NOT EXISTS (
                                SELECT 1
                                FROM performances p
                                WHERE p.event_id = e.event_id
                            )   
                        """,(del_event_id,))
