# Imports
from app.database import get_connection
from app.queries import get_events, get_event, get_performances, get_available_seats, get_user_reservations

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

if __name__ == "__main__":
    main()
