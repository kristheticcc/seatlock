# Imports
from app.database import get_connection

reservation_id = None

try:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                    INSERT INTO reservations (user_id, status)
                    VALUES (1, 'CONFIRMED')
                    RETURNING reservation_id;
            """)

            reservation_id = cur.fetchone()[0]

            # try inserting negative price to trigger rollback
            cur.execute("""
                    INSERT INTO reservation_items (reservation_id, perf_id, seat_id, price_at_booking)
                    VALUES (%s, 3, 29, -120.00);
            """, (reservation_id, ))

except Exception as e:
    print("Expected error: ", e)

# Confirming that reservation doesn't exist
with get_connection() as conn:
    with conn.cursor() as cur:
        cur.execute("""
                SELECT * FROM reservations
                WHERE reservation_id = %s;
        """, (reservation_id, ))

        print("Remaining records: ", cur.fetchall())