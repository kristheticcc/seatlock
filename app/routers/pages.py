from datetime import datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from psycopg import errors as pg_errors

from app.errors import UserNotSelected
from app.queries import (
    EventNotDeletable,
    delete_event,
    get_available_seats,
    get_event,
    get_events,
    get_performance,
    get_performances,
    get_user,
    get_user_reservations,
    get_users,
)
from app.reservations import (
    ReservationMissing,
    ReservationPreCancelled,
    ReservationUnowned,
    cancel_reservation,
    create_reservation,
)
from app.templating import templates

router = APIRouter()

def flash(request: Request, text: str, kind: str = 'info') -> None:
    request.session['flash'] = request.session.get('flash', []) + [{'kind': kind, 'text': text}]

# User validation and persistence across transactions
def render(request: Request, name: str, user=None, **context):
    context['user'] = user
    context['flashes'] = request.session.pop('flash', [])
    return templates.TemplateResponse(request=request, name=name, context=context)

def session_user(request: Request):
    if request.session.get('user_id'):
        return {'user_id': request.session['user_id'], 'full_name': request.session.get('user_name', 'User')}
    return None

# User must be selected to do anything on site
def require_user(request: Request):
    user_id = request.session.get('user_id')
    user = get_user(user_id) if user_id else None
    if user is None:
        request.session.pop('user_id', None)
        request.session.pop('user_name', None)
        raise UserNotSelected()
    return user

CurrentUser = Annotated[dict, Depends(require_user)]

def group_reservations(rows):
    grouped = {}
    for row in rows:
        res = grouped.setdefault(row['reservation_id'], {
            'reservation_id': row['reservation_id'],
            'created_at': row['created_at'],
            'status': row['status'],
            'event_name': row['event_name'],
            'starts_at': row['starts_at'],
            'venue_name': row['venue_name'],
            'city': row['city'],
            'seats': [],
            'total': Decimal('0'),
        })
        res['seats'].append(row)
        res['total'] += row['price_at_booking']
    return list(grouped.values())

def redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)

@router.get('/', response_class=HTMLResponse)
def select_user_page(request: Request):
    return render(request, 'users.html', user=session_user(request), users=get_users())

@router.post('/select-user')
def select_user(request: Request, user_id: Annotated[int, Form()]):
    user = get_user(user_id)
    if user is None:
        flash(request, 'That user does not exist.', 'error')
        return redirect('/')
    request.session['user_id'] = user['user_id']
    request.session['user_name'] = user['full_name']
    flash(request, f"Now booking as {user['full_name']}.", 'success')
    return redirect('/events')

@router.get('/events', response_class=HTMLResponse)
def browse_events(request: Request, user: CurrentUser):
    return render(request, 'events.html', user=user, events=get_events())

@router.get('/events/{event_id}', response_class=HTMLResponse)
def event_detail(request: Request, event_id: int, user: CurrentUser):
    event = get_event(event_id)
    if event is None:
        raise HTTPException(status_code=404, detail=f'Event {event_id} was not found.')
    performances = get_performances(event_id)
    now = datetime.now()
    for perf in performances:
        perf['is_past'] = perf['starts_at'] <= now
    return render(request, 'event.html', user=user, event=event, performances=performances)

@router.get('/performances/{perf_id}/seats', response_class=HTMLResponse)
def view_seats(request: Request, perf_id: int, user: CurrentUser):
    performance = get_performance(perf_id)
    if performance is None:
        raise HTTPException(status_code=404, detail=f'Performance {perf_id} was not found.')
    seats = get_available_seats(perf_id)
    sections = {}
    for seat in seats:
        sections.setdefault(seat['section_name'], []).append(seat)
    return render(
        request, 'seats.html', user=user,
        performance=performance,
        sections=sections,
        seat_count=len(seats),
        is_past=performance['starts_at'] <= datetime.now(),
    )

@router.post('/reservations')
def make_reservation(
    request: Request,
    user: CurrentUser,
    perf_id: Annotated[int, Form()],
    seat_ids: Annotated[list[int], Form()] = [],
):
    # Create a reservation for the logged in user
    # User is sent back to seat selection if something goes wrong
    seats_url = f'/performances/{perf_id}/seats'
    # Guard against empty submission
    if not seat_ids:
        flash(request, 'Select at least one seat.', 'error')
        return redirect(seats_url)
    try:
        reservation_id = create_reservation(user['user_id'], perf_id, seat_ids)
    # Error handling for concurrent bookings, value errors, and missing performances
    except ValueError as e:
        flash(request, str(e), 'error')
        return redirect(seats_url)
    except pg_errors.SerializationFailure:
        flash(request, 'Someone else just booked one of those seats. Please choose again.', 'error')
        return redirect(seats_url)
    except pg_errors.ForeignKeyViolation:
        flash(request, 'That performance or user could not be found.', 'error')
        return redirect('/events')
    flash(request, f'Reservation #{reservation_id} confirmed.', 'success')
    return redirect(f"/reservations/{user['user_id']}")

@router.get('/reservations/{user_id}', response_class=HTMLResponse)
def reservation_history(request: Request, user_id: int, user: CurrentUser):
    # Authorization for users, can only look at their own reservations
    if user_id != user['user_id']:
        raise HTTPException(status_code=403, detail='You can only view your own reservations.')
    reservations = group_reservations(get_user_reservations(user_id))
    return render(request, 'reservations.html', user=user, reservations=reservations)

@router.post('/reservations/{reservation_id}/cancel')
def cancel(request: Request, reservation_id: int, user: CurrentUser):
    # Passing user id lets the service verify ownership
    try:
        cancel_reservation(user['user_id'], reservation_id)
        flash(request, f'Reservation #{reservation_id} cancelled.', 'success')
    except (ReservationMissing, ReservationUnowned, ReservationPreCancelled) as e:
        flash(request, str(e), 'error')
    except pg_errors.SerializationFailure:
        flash(request, 'Could not cancel right now. Please try again.', 'error')
    return redirect(f"/reservations/{user['user_id']}")

@router.post('/events/{event_id}/delete')
def remove_event(request: Request, event_id: int, user: CurrentUser):
    try:
        delete_event(event_id)
    except EventNotDeletable as e:
        flash(request, str(e), 'error')
        # If event still exists, return to its page
        return redirect(f'/events/{event_id}' if get_event(event_id) else '/events')
    flash(request, f'Event {event_id} deleted.', 'success')
    return redirect('/events')