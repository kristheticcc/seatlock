# Imports
from app.database import get_connection
from datetime import datetime

# Function for reserving seat(s) for a performance for the user
def create_reservation(user_id, perf_id, seat_ids):
    # Validate seat ids (empty or duplicates)
    if not seat_ids or len(seat_ids) != len(set(seat_ids)):
        raise ValueError("Invalid seat selection")

    # Serializable transaction
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")

            # Get performance information
            cur.execute("""
                        SELECT venue_id, base_price, starts_at FROM performances
                        WHERE perf_id = %s;
            """, (perf_id, ))

            performance = cur.fetchone()    # save venue id, base price and start time

            if performance is None:
                raise ValueError("Performance does not exist")

            # Unpack the tuple
            venue_id, base_price, starts_at = performance

            # Raise error if the performance has already occurred
            if starts_at <= datetime.now():
                raise ValueError("Performance has already occurred")

            # Validate seat existence and venue
            cur.execute("""
                        SELECT seat_id FROM seats
                        WHERE seat_id = ANY(%s) AND venue_id = %s;
            """, (seat_ids, venue_id))

            valid_seats = cur.fetchall()

            if len(valid_seats) != len(seat_ids):
                raise ValueError("Invalid seats for this performance")