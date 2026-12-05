-- View for Reservation Totals

CREATE OR REPLACE VIEW reservation_totals AS
SELECT reservation_id, COUNT(*) AS seat_count, SUM(price_at_booking) AS total_amount
FROM reservation_items
GROUP BY reservation_id;