"""
Preferences Router for VibeVerse AI.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.services.preference_service import PreferenceService
from backend.schemas.api_schemas import (
    PreferenceItemCreate,
    PreferenceRatingUpdate,
    PreferenceLanguageUpdate,
    PreferenceMoodsUpdate,
    PreferenceStateResponse
)

router = APIRouter(prefix="/api/preferences", tags=["Preferences"])


@router.get("", response_model=PreferenceStateResponse)
def get_preferences(db: Session = Depends(get_db)):
    """Retrieve full authoritative preference state."""
    return PreferenceService.get_full_preference_state(db)


@router.post("/items", response_model=PreferenceStateResponse)
def add_preference_item(payload: PreferenceItemCreate, db: Session = Depends(get_db)):
    """Add or update an item preference. Monotonically increments version and recalculates AI state."""
    try:
        state, _ = PreferenceService.add_or_update_item(
            db=db,
            item_id=payload.item_id,
            item_type=payload.item_type,
            interaction=payload.interaction,
            rating=payload.rating
        )
        return state
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/items/{item_id}", response_model=PreferenceStateResponse)
def remove_preference_item(
    item_id: str,
    item_type: str = Query(..., description="'song', 'movie', or 'series'"),
    db: Session = Depends(get_db)
):
    """Remove a preference item. Increments version and refreshes dependent AI profile."""
    state, _ = PreferenceService.remove_item(db=db, item_id=item_id, item_type=item_type)
    return state


@router.post("/ratings", response_model=PreferenceStateResponse)
def update_rating(payload: PreferenceRatingUpdate, db: Session = Depends(get_db)):
    """Update item rating and adjust recommendation weights."""
    try:
        state, _ = PreferenceService.update_rating(
            db=db,
            item_id=payload.item_id,
            item_type=payload.item_type,
            rating=payload.rating
        )
        return state
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/language", response_model=PreferenceStateResponse)
def update_language(payload: PreferenceLanguageUpdate, db: Session = Depends(get_db)):
    """Set global language preference filter ('All Languages', 'English', or 'Hindi')."""
    try:
        state, _ = PreferenceService.set_language_preference(
            db=db,
            preferred_language=payload.preferred_language
        )
        return state
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/moods", response_model=PreferenceStateResponse)
def update_moods(payload: PreferenceMoodsUpdate, db: Session = Depends(get_db)):
    """Set preferred moods."""
    state, _ = PreferenceService.set_selected_moods(db=db, moods=payload.moods)
    return state
