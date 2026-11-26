"""
Recommendations Router: Serves cross-domain recommendations and Mood Lab story matching.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.services.recommendation_service import RecommendationService
from backend.services.cache_service import CacheService
from backend.schemas.api_schemas import (
    RecommendationResponse,
    MoodToStoryRequest,
    MoodToStoryResponse
)

router = APIRouter(prefix="/api/recommendations", tags=["Recommendations"])


@router.get("/music-to-movies", response_model=RecommendationResponse)
def get_music_to_movies(
    language: Optional[str] = Query(None, description="'All Languages', 'English', or 'Hindi'"),
    db: Session = Depends(get_db)
):
    """Recommend movies based on user's music preferences."""
    return RecommendationService.get_music_to_movies(db, language_filter=language)


@router.get("/music-to-series", response_model=RecommendationResponse)
def get_music_to_series(
    language: Optional[str] = Query(None, description="'All Languages', 'English', or 'Hindi'"),
    db: Session = Depends(get_db)
):
    """Recommend web series based on user's music preferences."""
    return RecommendationService.get_music_to_series(db, language_filter=language)


@router.get("/cinema-to-music", response_model=RecommendationResponse)
def get_cinema_to_music(
    language: Optional[str] = Query(None, description="'All Languages', 'English', or 'Hindi'"),
    db: Session = Depends(get_db)
):
    """Reverse recommendations: Recommend songs based on user's movie & series preferences."""
    return RecommendationService.get_cinema_to_music(db, language_filter=language)


@router.post("/mood-to-story", response_model=MoodToStoryResponse)
def match_mood_to_story(payload: MoodToStoryRequest, db: Session = Depends(get_db)):
    """Mood Lab: Discover matching movies and series from song selections and mood."""
    return RecommendationService.get_mood_to_story(
        db=db,
        song_ids=payload.song_ids,
        manual_mood=payload.manual_mood,
        intensity=payload.intensity,
        language=payload.language
    )


@router.post("/refresh")
def refresh_recommendations(db: Session = Depends(get_db)):
    """Explicitly invalidate caches and re-rank recommendations."""
    CacheService.invalidate_user_cache(db, "default_user")
    return {"message": "Caches invalidated. Fresh calculations enabled."}
