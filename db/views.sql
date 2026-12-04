-- View for Reservation Totals

CREATE VIEW reservation_totals AS
SELECT reservations.reservation_id, COUNT(DISTINCT reservation_items.item_id) AS seat_count, SUM(reservation_items.price_at_booking) AS total_amount
FROM reservations, reservation_items
JOIN reservation_items
    ON reservations.reservation_id = reservation_items.reservation_id
GROUP BY reservations.reservation_id;