from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from ..auth import get_current_admin
from ..database import get_db
from ..models import Tour
from ..schemas import TourOut, TourCreate, TourUpdate

router = APIRouter()


@router.get("")
def list_tours(
        db: Session = Depends(get_db),
        search: Optional[str] = Query(None),
        country: Optional[str] = Query(None),
        min_price: Optional[float] = Query(None),
        max_price: Optional[float] = Query(None),
        min_days: Optional[int] = Query(None),
        max_days: Optional[int] = Query(None),
        sort: Optional[str] = Query(None),
):
    q = db.query(Tour).filter(Tour.is_active.is_(True))

    if search:
        like = f"%{search}%"
        q = q.filter((Tour.title.ilike(like)) | (Tour.description.ilike(like)) | (Tour.country.ilike(like)))
    if country:
        q = q.filter(Tour.country.ilike(f"%{country}%"))
    if min_price is not None:
        q = q.filter(Tour.price >= min_price)
    if max_price is not None:
        q = q.filter(Tour.price <= max_price)
    if min_days is not None:
        q = q.filter(Tour.duration_days >= min_days)
    if max_days is not None:
        q = q.filter(Tour.duration_days <= max_days)

    if sort == "price_asc":
        q = q.order_by(Tour.price.asc())
    elif sort == "price_desc":
        q = q.order_by(Tour.price.desc())
    elif sort == "rating":
        q = q.order_by(Tour.rating.desc())

    tours = q.all()
    return {"data": [TourOut.from_orm_tour(t) for t in tours]}


@router.get("/{tour_id}", response_model=TourOut)
def get_tour(tour_id: int, db: Session = Depends(get_db)):
    tour = db.query(Tour).filter(Tour.id == tour_id, Tour.is_active.is_(True)).first()
    if not tour:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Тур не найден")
    return TourOut.from_orm_tour(tour)


@router.post("", dependencies=[Depends(get_current_admin)])
def create_tour(payload: TourCreate, db: Session = Depends(get_db)):
    tour = Tour(
        title=payload.name,
        country=payload.country,
        city=payload.city,
        description=payload.description or "",
        price=payload.price,
        duration_days=payload.days_count,
        nights=payload.days_count,
        people_count=payload.peoples_count,
        image_url=payload.image_url,
        rating=payload.rating,
        tags=payload.tags or [],
        starting_date=payload.starting_date,
        is_active=True,
    )
    db.add(tour)
    db.commit()
    db.refresh(tour)
    return {"message": "Tour was successfully created", "data": TourOut.from_orm_tour(tour)}


@router.put("/{tour_id}", dependencies=[Depends(get_current_admin)])
def update_tour(tour_id: int, payload: TourUpdate, db: Session = Depends(get_db)):
    tour = db.query(Tour).filter(Tour.id == tour_id).first()
    if not tour:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Тур не найден")

    if payload.name is not None:
        tour.title = payload.name
    if payload.country is not None:
        tour.country = payload.country
    if payload.city is not None:
        tour.city = payload.city
    if payload.description is not None:
        tour.description = payload.description
    if payload.price is not None:
        tour.price = payload.price
    if payload.days_count is not None:
        tour.duration_days = payload.days_count
        tour.nights = payload.days_count
    if payload.peoples_count is not None:
        tour.people_count = payload.peoples_count
    if payload.starting_date is not None:
        tour.starting_date = payload.starting_date
    if payload.image_url is not None:
        tour.image_url = payload.image_url
    if payload.tags is not None:
        tour.tags = payload.tags
    if payload.rating is not None:
        tour.rating = payload.rating
    if payload.is_active is not None:
        tour.is_active = payload.is_active

    db.commit()
    db.refresh(tour)
    return {"message": "Tour updated", "data": TourOut.from_orm_tour(tour)}


@router.delete("/{tour_id}", dependencies=[Depends(get_current_admin)])
def delete_tour(tour_id: int, db: Session = Depends(get_db)):
    tour = db.query(Tour).filter(Tour.id == tour_id).first()
    if not tour:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Тур не найден")
    tour.is_active = False
    db.commit()
    return {"message": "Tour deleted"}