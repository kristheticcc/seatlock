-- Index for Performances
CREATE INDEX PerfInd ON
    performances(event_id);

-- Index for Reservations
CREATE INDEX ResInd ON
    reservations(user_id);

-- Index for Reservation Items
CREATE INDEX ResItemInd ON
    reservation_items(perf_id, seat_id);

--Index for Audit Log
CREATE INDEX AudLogInd ON
    audit_logs(reservation_id);