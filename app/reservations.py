# Imports
from app.database import get_connection
from datetime import datetime

class ReservationMissing(Exception):
    """Reservation not found"""

class ReservationUnowned(Exception):
    """Reservation not owned by entered user"""

class ReservationPreCancelled(Exception):
    """Reservation already cancelled"""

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

            # Check for existing bookings
            cur.execute("""
                        SELECT ri.seat_id FROM reservation_items AS ri
                        JOIN reservations AS r
                        ON ri.reservation_id = r.reservation_id
                        AND ri.seat_id = ANY(%s)
                        AND ri.perf_id = %s
                        AND r.status = 'CONFIRMED'
            """, (seat_ids, perf_id))

            booked_seats = cur.fetchall()

            # If one or more seats are already booked
            if booked_seats:
                raise ValueError("One or more seats already booked")

            # Insert the reservation
            cur.execute("""
                        INSERT INTO reservations (user_id, status)
                        VALUES (%s, 'CONFIRMED')
                        RETURNING reservation_id
            """, (user_id, ))

            # Fetch the reservation id
            reservation_id = cur.fetchone()[0]

            # Insert reservation items
            for seat_id in seat_ids:
                cur.execute("""
                            INSERT INTO reservation_items (reservation_id, perf_id, seat_id, price_at_booking)
                            VALUES (%s, %s, %s, %s)
                """, (reservation_id, perf_id, seat_id, base_price))

            # return the reservation id
            return reservation_id
        
def cancel_reservation(user_id,reservation_id):
     # Serializable transaction
    with get_connection() as conn:
        with conn.cursor() as cur:
            # Serializable transaction
            cur.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
            cur.execute("""
                        SELECT user_id, status
                        FROM reservations
                        WHERE reservation_id = %s
                        FOR UPDATE
                        """,(reservation_id,))
            row = cur.fetchone()
            # Validate reservation existence
            if row is None:
                raise ReservationMissing(
                    f'Reservation #{reservation_id} does not exist'
                )
            
            owner_id, current_status = row
            # Validate user id for protection
            if owner_id != user_id:
                raise ReservationUnowned(
                    f'Reservation #{reservation_id} not owned by user {user_id}'
                )
            # Validate cancellation status
            if current_status == 'CANCELLED':
                raise ReservationPreCancelled(
                    f'Reservation already has status of cancelled'
                )
            # Update cancellation status after all checks are passed
            cur.execute(
                """
                UPDATE reservations
                SET status = 'CANCELLED'
                WHERE reservation_id = %s
                """,(reservation_id,))
    # Return status of true and cancelled reservation id
    return {
        'success': True,
        'reservation_id': reservation_id,
    }