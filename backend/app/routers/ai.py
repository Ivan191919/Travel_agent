from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Tour
from ..schemas import QuizRequest, RecommendResponse, RecommendationItem, TourOut
from ..services.ai_recommender import recommend

router = APIRouter()


@router.post("/recommend", response_model=RecommendResponse)
async def ai_recommend(quiz: QuizRequest, db: Session = Depends(get_db)):
    tours = db.query(Tour).filter(Tour.is_active.is_(True)).all()
    result = await recommend(tours, quiz)
    items = [
        RecommendationItem(tour=TourOut.from_orm_tour(r["tour"]), score=r["score"], reason=r["reason"])
        for r in result["recommendations"]
    ]
    return RecommendResponse(
        recommendations=items,
        route_summary=result.get("route_summary"),
        source=result["source"],
    )