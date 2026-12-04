-- Trigger function to insert audit log record on reservation status change
CREATE OR REPLACE FUNCTION reservation_audit_log()
RETURNS TRIGGER AS $$
BEGIN 
    INSERT INTO audit_logs (reservation_id, old_status, new_status)
    VALUES (NEW.reservation_id, OLD.status, NEW.status);
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- Trigger on reservations update
CREATE TRIGGER trigger_audit_log
AFTER UPDATE ON reservations
FOR EACH ROW
WHEN (OLD.status IS DISTINCT FROM NEW.status)
EXECUTE FUNCTION reservation_audit_log();