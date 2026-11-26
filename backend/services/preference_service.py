"""
Central Preference Service for VibeVerse AI.
The SINGLE SOURCE OF TRUTH for all user entertainment preferences.
Enforces monotonic preference_version incrementing, dependency-aware invalidation,
and atomic state synchronization.
"""

from datetime import datetime, timezone
from typing import Optional, List, Dict, Any, Tuple
from sqlalchemy.orm import Session

from backend.models.entities import (
    UserPreference,
    PreferenceItem,
    MusicItem,
    EntertainmentItem
)
from backend.services.cache_service import CacheService
from backend.services.profile_service import ProfileService
from backend.services.recommendation_service import RecommendationService


def utc_now():
    return datetime.now(timezone.utc)


class PreferenceService:
    @staticmethod
    def get_or_create_user_preference(db: Session, user_id: str = "default_user") -> UserPreference:
        """Fetch or initialize the single source of truth UserPreference record."""
        user_pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        if not user_pref:
            user_pref = UserPreference(
                user_id=user_id,
                current_version=1,
                preferred_language="All Languages",
                selected_moods_json="[]",
                updated_at=utc_now()
            )
            db.add(user_pref)
            db.commit()
            db.refresh(user_pref)
        return user_pref

    @staticmethod
    def get_full_preference_state(db: Session, user_id: str = "default_user") -> Dict[str, Any]:
        """Fetch full preference state including populated item metadata."""
        user_pref = PreferenceService.get_or_create_user_preference(db, user_id)
        pref_items = db.query(PreferenceItem).filter(PreferenceItem.user_id == user_id).all()

        populated_items = []
        for pi in pref_items:
            item_data = {
                "item_id": pi.item_id,
                "item_type": pi.item_type,
                "interaction": pi.interaction,
                "rating": pi.rating,
                "title": None,
                "original_title": None,
                "subtitle": None,
                "language": None,
                "genres": [],
                "mood_tags": []
            }
            if pi.item_type == "song":
                song = db.query(MusicItem).filter(MusicItem.id == pi.item_id).first()
                if song:
                    item_data.update({
                        "title": song.title,
                        "original_title": song.original_title,
                        "subtitle": song.artist,
                        "language": song.language,
                        "genres": song.genres,
                        "mood_tags": song.mood_tags
                    })
            elif pi.item_type in ("movie", "series"):
                ent = db.query(EntertainmentItem).filter(EntertainmentItem.id == pi.item_id).first()
                if ent:
                    item_data.update({
                        "title": ent.title,
                        "original_title": ent.original_title,
                        "subtitle": ent.director if ent.item_type == "movie" else f"{ent.seasons} Seasons",
                        "language": ent.language,
                        "genres": ent.genres,
                        "mood_tags": ent.mood_profile
                    })
            populated_items.append(item_data)

        return {
            "user_id": user_id,
            "current_version": user_pref.current_version,
            "preferred_language": user_pref.preferred_language,
            "selected_moods": user_pref.selected_moods,
            "items": populated_items,
            "updated_at": user_pref.updated_at.isoformat() if user_pref.updated_at else utc_now().isoformat()
        }

    @staticmethod
    def add_or_update_item(
        db: Session,
        item_id: str,
        item_type: str,
        interaction: str = "favorite",
        rating: Optional[float] = None,
        user_id: str = "default_user"
    ) -> Tuple[Dict[str, Any], int]:
        """
        Add or update a preference item (song, movie, or series).
        Atomically increments preference_version and invalidates derived AI results.
        """
        # Step 1: Validate item existence
        if item_type == "song":
            exists = db.query(MusicItem).filter(MusicItem.id == item_id).first()
        else:
            exists = db.query(EntertainmentItem).filter(
                EntertainmentItem.id == item_id,
                EntertainmentItem.item_type == item_type
            ).first()
        
        if not exists:
            raise ValueError(f"Item {item_id} of type {item_type} does not exist in catalog.")

        # Step 2: Persist preference in DB
        user_pref = PreferenceService.get_or_create_user_preference(db, user_id)
        
        pref_item = db.query(PreferenceItem).filter(
            PreferenceItem.user_id == user_id,
            PreferenceItem.item_id == item_id,
            PreferenceItem.item_type == item_type
        ).first()

        if pref_item:
            pref_item.interaction = interaction
            if rating is not None:
                pref_item.rating = rating
            pref_item.updated_at = utc_now()
        else:
            pref_item = PreferenceItem(
                user_id=user_id,
                item_id=item_id,
                item_type=item_type,
                interaction=interaction,
                rating=rating,
                created_at=utc_now(),
                updated_at=utc_now()
            )
            db.add(pref_item)

        # Step 3: Increment version number monotonically
        user_pref.current_version += 1
        user_pref.updated_at = utc_now()
        db.commit()
        db.refresh(user_pref)

        # Step 4: Invalidate dependent caches
        CacheService.invalidate_user_cache(db, user_id)

        # Step 5 & 6: Dependency-aware recalculation
        profile_data, new_version = ProfileService.recalculate_profile(db, user_id, user_pref.current_version)

        # Step 7: Return synchronized state
        full_state = PreferenceService.get_full_preference_state(db, user_id)
        return full_state, user_pref.current_version

    @staticmethod
    def remove_item(
        db: Session,
        item_id: str,
        item_type: str,
        user_id: str = "default_user"
    ) -> Tuple[Dict[str, Any], int]:
        """
        Remove an item from preferences.
        Atomically increments version and recalculates dependencies.
        """
        user_pref = PreferenceService.get_or_create_user_preference(db, user_id)
        
        deleted_count = db.query(PreferenceItem).filter(
            PreferenceItem.user_id == user_id,
            PreferenceItem.item_id == item_id,
            PreferenceItem.item_type == item_type
        ).delete()

        if deleted_count > 0:
            user_pref.current_version += 1
            user_pref.updated_at = utc_now()
            db.commit()
            db.refresh(user_pref)

            CacheService.invalidate_user_cache(db, user_id)
            ProfileService.recalculate_profile(db, user_id, user_pref.current_version)

        full_state = PreferenceService.get_full_preference_state(db, user_id)
        return full_state, user_pref.current_version

    @staticmethod
    def update_rating(
        db: Session,
        item_id: str,
        item_type: str,
        rating: float,
        user_id: str = "default_user"
    ) -> Tuple[Dict[str, Any], int]:
        """Update an item's rating and re-weight recommendations."""
        return PreferenceService.add_or_update_item(
            db=db,
            item_id=item_id,
            item_type=item_type,
            interaction="favorite",
            rating=rating,
            user_id=user_id
        )

    @staticmethod
    def set_language_preference(
        db: Session,
        preferred_language: str,
        user_id: str = "default_user"
    ) -> Tuple[Dict[str, Any], int]:
        """Update preferred language filter (All Languages, English, Hindi)."""
        valid_langs = ["All Languages", "English", "Hindi"]
        if preferred_language not in valid_langs:
            raise ValueError(f"Language must be one of {valid_langs}")

        user_pref = PreferenceService.get_or_create_user_preference(db, user_id)
        if user_pref.preferred_language != preferred_language:
            user_pref.preferred_language = preferred_language
            user_pref.current_version += 1
            user_pref.updated_at = utc_now()
            db.commit()
            db.refresh(user_pref)
            CacheService.invalidate_user_cache(db, user_id)

        full_state = PreferenceService.get_full_preference_state(db, user_id)
        return full_state, user_pref.current_version

    @staticmethod
    def set_selected_moods(
        db: Session,
        moods: List[str],
        user_id: str = "default_user"
    ) -> Tuple[Dict[str, Any], int]:
        """Update general mood selections."""
        import json
        user_pref = PreferenceService.get_or_create_user_preference(db, user_id)
        user_pref.selected_moods_json = json.dumps(moods, ensure_ascii=False)
        user_pref.current_version += 1
        user_pref.updated_at = utc_now()
        db.commit()
        db.refresh(user_pref)

        CacheService.invalidate_user_cache(db, user_id)
        full_state = PreferenceService.get_full_preference_state(db, user_id)
        return full_state, user_pref.current_version
