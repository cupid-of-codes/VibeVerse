"""
Profile Router: Serves music and entertainment personality profiles and sync status.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.services.profile_service import ProfileService
from backend.services.preference_service import PreferenceService

router = APIRouter(prefix="/api/profile", tags=["Profile"])


@router.get("")
def get_profile(db: Session = Depends(get_db)):
    """Fetch current user AI profile snapshots (music personality, entertainment personality, analytics)."""
    profile_data, _ = ProfileService.get_or_calculate_profile(db)
    return profile_data


@router.post("/recalculate")
def recalculate_profile(db: Session = Depends(get_db)):
    """Force fresh recalculation of AI profile."""
    pref = PreferenceService.get_or_create_user_preference(db)
    profile_data, _ = ProfileService.recalculate_profile(db, pref.user_id, pref.current_version)
    return profile_data


@router.get("/status")
def get_profile_status(db: Session = Depends(get_db)):
    """Get status indicator info: current version and timestamp."""
    pref = PreferenceService.get_or_create_user_preference(db)
    return {
        "user_id": pref.user_id,
        "current_version": pref.current_version,
        "is_up_to_date": True,
        "updated_at": pref.updated_at.isoformat() if pref.updated_at else ""
    }
