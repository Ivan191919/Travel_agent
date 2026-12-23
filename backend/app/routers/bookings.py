from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth import get_current_user, get_current_admin
from ..database import get_db
from ..models import Booking, BookingStatus, Tour, User, UserRole, STATUS_TO_LEGACY, STATUS_ALIASES
from ..schemas import BookingCreate, BookingOut, BookingStatusUpdate, TourOut, UserOut

router = APIRouter()


def _booking_out(b: Booking) -> dict:
    return {
        "id": b.id,
        "user_id": b.user_id,
        "tour_id": b.tour_id,
        "status": STATUS_TO_LEGACY.get(b.status, "Waiting."),
        "status_raw": b.status.value,
        "people_count": b.people_count,
        "total_price": b.total_price,
        "created_at": b.created_at,
        "tour": TourOut.from_orm_tour(b.tour) if b.tour else None,
        "user": UserOut.model_validate(b.user) if b.user else None,
    }


@router.post("")
def create_booking(payload: BookingCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tour = db.query(Tour).filter(Tour.id == payload.tour_id).first()
    if tour is None or not tour.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Тур не найден")
    if payload.people_count < 1:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail="Количество человек должно быть не менее 1")

    booking = Booking(
        user_id=current.id,
        tour_id=tour.id,
        status=BookingStatus.pending,
        people_count=payload.people_count,
        total_price=tour.price * payload.people_count,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return {"message": "Booking created", "data": _booking_out(booking)}


@router.get("/my")
def my_bookings(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bookings = db.query(Booking).filter(Booking.user_id == current.id).order_by(Booking.id.desc()).all()
    return {"data": [_booking_out(b) for b in bookings]}


@router.get("", dependencies=[Depends(get_current_admin)])
def all_bookings(db: Session = Depends(get_db)):
    bookings = db.query(Booking).order_by(Booking.id.desc()).all()
    return {"data": [_booking_out(b) for b in bookings]}


@router.patch("/{booking_id}/status", dependencies=[Depends(get_current_admin)])
@router.put("/{booking_id}/status", dependencies=[Depends(get_current_admin)])
def update_status(booking_id: int, payload: BookingStatusUpdate, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заявка не найдена")

    raw = (payload.status or "").strip().lower()
    new_status = STATUS_ALIASES.get(raw)
    if new_status is None:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Некорректный статус")

    booking.status = new_status
    db.commit()
    db.refresh(booking)
    return {"message": "Status updated", "data": _booking_out(booking)}


@router.delete("/{booking_id}")
def delete_booking(booking_id: int, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заявка не найдена")
    if booking.user_id != current.id and current.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Нет прав на удаление")

    db.delete(booking)
    db.commit()
    return {"message": "Booking deleted"}