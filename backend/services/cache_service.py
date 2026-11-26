"""
Cache Service: Manages version-aware recommendation and calculation caching.
Guarantees that stale results are invalidated the instant user preferences update.
"""

import json
from typing import Optional, Any
from sqlalchemy.orm import Session
from backend.models.entities import RecommendationCache


class CacheService:
    @staticmethod
    def get_cache(
        db: Session,
        user_id: str,
        preference_version: int,
        recommendation_type: str,
        language_filter: str,
        algo_version: str = "v2"
    ) -> Optional[Any]:
        """Retrieve cached result only if the preference_version matches exactly."""
        cache_key = f"rec:{user_id}:v{preference_version}:{recommendation_type}:{language_filter}:{algo_version}"
        entry = db.query(RecommendationCache).filter(
            RecommendationCache.cache_key == cache_key,
            RecommendationCache.preference_version == preference_version
        ).first()

        if entry:
            return json.loads(entry.results_json)
        return None

    @staticmethod
    def set_cache(
        db: Session,
        user_id: str,
        preference_version: int,
        recommendation_type: str,
        language_filter: str,
        results: Any,
        algo_version: str = "v2"
    ):
        """Store results with strict preference version tagging."""
        cache_key = f"rec:{user_id}:v{preference_version}:{recommendation_type}:{language_filter}:{algo_version}"
        # Delete any existing entry with this key
        db.query(RecommendationCache).filter(RecommendationCache.cache_key == cache_key).delete()
        
        entry = RecommendationCache(
            cache_key=cache_key,
            user_id=user_id,
            preference_version=preference_version,
            recommendation_type=recommendation_type,
            language_filter=language_filter,
            results_json=json.dumps(results, ensure_ascii=False)
        )
        db.add(entry)
        db.commit()

    @staticmethod
    def invalidate_user_cache(db: Session, user_id: str):
        """Invalidate all recommendation caches for a user when preferences change."""
        db.query(RecommendationCache).filter(RecommendationCache.user_id == user_id).delete()
        db.commit()
