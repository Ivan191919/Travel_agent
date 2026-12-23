from datetime import date, datetime
from typing import Optional, List, Any

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator, AliasChoices, Field

from .models import UserRole, BookingStatus, STATUS_TO_LEGACY


# ---------- Auth / Users ----------

class RegisterRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    first_name: str = Field(..., validation_alias=AliasChoices("first_name", "firstname", "firstName", "name"))
    last_name: str = Field(..., validation_alias=AliasChoices("last_name", "lastname", "lastName", "surname"))
    patronymic: Optional[str] = None
    birth_date: Optional[date] = Field(None, validation_alias=AliasChoices("birth_date", "date_of_birth"))
    country: Optional[str] = None
    phone: Optional[str] = Field(None, validation_alias=AliasChoices("phone", "telephone_number"))
    email: EmailStr
    passport_series: Optional[str] = None
    passport_number: Optional[str] = None
    password: str

    @field_validator("birth_date")
    @classmethod
    def check_age(cls, v: Optional[date]):
        if v is not None:
            today = date.today()
            age = today.year - v.year - ((today.month, today.day) < (v.month, v.day))
            if age < 18:
                raise ValueError("Регистрация доступна только пользователям старше 18 лет")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    first_name: str
    last_name: str
    patronymic: Optional[str] = None
    birth_date: Optional[date] = None
    country: Optional[str] = None
    phone: Optional[str] = None
    passport_series: Optional[str] = None
    passport_number: Optional[str] = None
    role: UserRole
    created_at: Optional[datetime] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[UserOut] = None


# ---------- Tours ----------

class TourOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    name: str
    country: str
    city: Optional[str] = None
    description: str
    price: float
    days_count: int
    peoples_count: int
    nights: Optional[int] = None
    image_url: Optional[str] = None
    rating: float = 0.0
    tags: List[str] = []
    starting_date: Optional[date] = None
    is_active: bool = True

    @classmethod
    def from_orm_tour(cls, tour):
        return cls(
            id=tour.id,
            title=tour.title,
            name=tour.title,
            country=tour.country,
            city=tour.city,
            description=tour.description,
            price=tour.price,
            days_count=tour.duration_days,
            peoples_count=tour.people_count,
            nights=tour.nights,
            image_url=tour.image_url,
            rating=tour.rating,
            tags=tour.tags or [],
            starting_date=tour.starting_date,
            is_active=tour.is_active,
        )


class TourCreate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(..., validation_alias=AliasChoices("name", "title"))
    country: str
    city: Optional[str] = None
    description: str = ""
    price: float
    days_count: int = Field(..., validation_alias=AliasChoices("days_count", "duration_days"))
    peoples_count: int = Field(1, validation_alias=AliasChoices("peoples_count", "people_count"))
    starting_date: Optional[date] = None
    image_url: Optional[str] = None
    tags: List[str] = []
    rating: float = 0.0


class TourUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: Optional[str] = Field(None, validation_alias=AliasChoices("name", "title"))
    country: Optional[str] = None
    city: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    days_count: Optional[int] = Field(None, validation_alias=AliasChoices("days_count", "duration_days"))
    peoples_count: Optional[int] = Field(None, validation_alias=AliasChoices("peoples_count", "people_count"))
    starting_date: Optional[date] = None
    image_url: Optional[str] = None
    tags: Optional[List[str]] = None
    rating: Optional[float] = None
    is_active: Optional[bool] = None


# ---------- Bookings ----------

class BookingCreate(BaseModel):
    tour_id: int
    people_count: int = 1


class BookingStatusUpdate(BaseModel):
    status: str


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    tour_id: int
    status: str
    status_raw: str
    people_count: int
    total_price: float
    created_at: Optional[datetime] = None
    tour: Optional[TourOut] = None
    user: Optional[UserOut] = None


# ---------- AI ----------

class QuizRequest(BaseModel):
    character: Optional[str] = None
    energy: Optional[str] = None
    budget: Optional[str] = None
    climate: Optional[str] = None
    interests: List[str] = []
    duration_days: Optional[int] = None
    people_count: Optional[int] = None
    free_text: Optional[str] = None


class RecommendationItem(BaseModel):
    tour: TourOut
    score: float
    reason: str


class RecommendResponse(BaseModel):
    recommendations: List[RecommendationItem]
    route_summary: Optional[str] = None
    source: str