from fastapi import APIRouter, HTTPException
from psycopg import errors as pg_errors
from pydantic import BaseModel, Field
from app.queries import (
    get_available_seats,
    get_event,
    get_events,
    get_performances,
    get_user_reservations,
    delete_event,
    get_users,
    EventNotDeletable,
    get_performance
)
from app.reservations import create_reservation, cancel_reservation, ReservationMissing, ReservationUnowned, ReservationPreCancelled


router = APIRouter()

class ReservationRequest(BaseModel):
    user_id: int
    performance_id: int
    seat_ids: list[int] = Field(min_length = 1)

@router.get('/')
def list_users():
    return get_users()

@router.get('/events')
def list_events():
    return get_events()

@router.get('/events/{event_id}')
def read_event(event_id: int):
    event = get_event(event_id)
    if not event:
        raise HTTPException(status_code = 404, detail = f'Event {event_id} not found')
    return event

@router.get('/performances/{perf_id}/seats')
def view_seats_avail(perf_id: int):
    if not get_performance(perf_id):
        raise HTTPException(
            status_code = 404,
            detail = f'Performance {perf_id} not found'
        )

    return get_available_seats(perf_id)

@router.get('/reservations/{user_id}')
def reservation_history(user_id: int):
    res_hist = get_user_reservations(user_id)
    return res_hist

@router.post('/reservations')
def create_res(body: ReservationRequest):
    try:
        return create_reservation(body.user_id,body.performance_id,body.seat_ids)
    except ValueError as e:
        raise HTTPException(status_code = 409, detail = str(e))
    except pg_errors.SerializationFailure:
        raise HTTPException(409, 'Those seats were just taken, please try again')
    except pg_errors.ForeignKeyViolation:
        raise HTTPException(404, 'User or performance not found')
    
    
@router.post('/reservations/{reservation_id}/cancel')
def delete_res(user_id: int, reservation_id: int):
    try:
        return cancel_reservation(user_id,reservation_id)
    except ReservationMissing as e:
        raise HTTPException(404, str(e))
    except ReservationUnowned as e:
        raise HTTPException(403, str(e))
    except ReservationPreCancelled as e:
        raise HTTPException(409, str(e))

@router.post('/events/{event_id}/delete')
def cancel_event(event_id: int):
    try:
       return delete_event(event_id)
    except EventNotDeletable as e:
        raise HTTPException(status_code = 409, detail = str(e))
