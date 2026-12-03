# Imports
from app.database import get_connection
from app.queries import get_events, get_event, get_performances, get_available_seats, get_user_reservations
from app.reservations import create_reservation, cancel_reservation

def main():

    # Temp test
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database();")
            print(cur.fetchone())

    # All events
    print("All events:", get_events())

    # Event for event id 1
    print("Event info for event id 1: ",get_event(1))

    # Event for event id 999
    print("Event info for event id 999: ",get_event(999))

    # Performances for event id 1
    print("Performances for event id 1: ", get_performances(1))

    # All available seats for a performance with performance id=1
    print("Available seats for performance with performance id 1: ", get_available_seats(1))

    # All available seats for a performance with performance id=3
    print("Available seats for performance with performance id 3: ", get_available_seats(3))

    # All reservations by user with user id=1
    print("All reservations by user with user id 1: ", get_user_reservations(1))

    # All reservations by user with user id=3
    print("All reservations by user with user id 3: ", get_user_reservations(3))

    # All reservations by user with user id=999
    print("All reservations by user with user id 999: ", get_user_reservations(999))

    # Booking a seat test : by user id, performance id, and seat ids
    print(create_reservation(1, 3, [29, 30]))

    # Verify seats and user reservations after booking - commented after test
    print(get_available_seats(3))
    print(get_user_reservations(1))

    # Double booking prevention
    try:
        print(create_reservation(2, 3, [29, 31]))
    except ValueError as e:
        print(e)

    # Verify that seat 31 remains available
    print(get_available_seats(3))

    # Reservation Totals Views Test
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM reservation_totals;")
            print(cur.fetchall())

    # Audit Log Test
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM audit_log;")
            print(cur.fetchall())

    # Index Verification
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""" 
            SELECT tablename, indexname
            FROM pg_indexes
            WHERE schemaname = 'public'
            ORDER BY tablename, indexname;
            """)
            for index in cur.fetchall():
                print(index)

if __name__ == "__main__":
    main()
