"""
Recommendation Service: Interfaces database, caching, and ML engines to produce
responsive, version-tagged cross-domain recommendations.
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from backend.models.entities import (
    UserPreference,
    PreferenceItem,
    MusicItem,
    EntertainmentItem
)
from backend.ml.recommendation_engine import CrossDomainRecommendationEngine
from backend.services.cache_service import CacheService

engine = CrossDomainRecommendationEngine()


class RecommendationService:
    @staticmethod
    def _get_user_version(db: Session, user_id: str) -> int:
        pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        return pref.current_version if pref else 1

    @staticmethod
    def _get_source_items(db: Session, user_id: str, target_types: List[str]) -> List[Dict[str, Any]]:
        """Retrieve user's favorite/rated source items with metadata."""
        pref_items = db.query(PreferenceItem).filter(
            PreferenceItem.user_id == user_id,
            PreferenceItem.item_type.in_(target_types)
        ).all()

        source_items = []
        for pi in pref_items:
            if pi.item_type == "song":
                item = db.query(MusicItem).filter(MusicItem.id == pi.item_id).first()
                if item:
                    source_items.append({
                        "id": item.id,
                        "title": item.title,
                        "original_title": item.original_title,
                        "genres": item.genres,
                        "mood_tags": item.mood_tags,
                        "themes": item.themes,
                        "description": item.description,
                        "interaction": pi.interaction,
                        "rating": pi.rating
                    })
            else:
                item = db.query(EntertainmentItem).filter(EntertainmentItem.id == pi.item_id).first()
                if item:
                    source_items.append({
                        "id": item.id,
                        "title": item.title,
                        "original_title": item.original_title,
                        "genres": item.genres,
                        "mood_profile": item.mood_profile,
                        "themes": item.themes,
                        "description": item.description,
                        "interaction": pi.interaction,
                        "rating": pi.rating
                    })
        return source_items

    @staticmethod
    def get_music_to_movies(
        db: Session,
        user_id: str = "default_user",
        language_filter: Optional[str] = None
    ) -> Dict[str, Any]:
        """Music -> Movies recommendations."""
        pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        version = pref.current_version if pref else 1
        lang = language_filter or (pref.preferred_language if pref else "All Languages")

        # Check Cache
        cached = CacheService.get_cache(db, user_id, version, "music_to_movies", lang)
        if cached:
            return cached

        source_songs = RecommendationService._get_source_items(db, user_id, ["song"])
        candidate_movies = db.query(EntertainmentItem).filter(EntertainmentItem.item_type == "movie").all()

        results = engine.rank_candidates(
            source_items=source_songs,
            candidate_items=candidate_movies,
            target_item_type="movie",
            language_filter=lang,
            top_k=10
        )

        response = {
            "preference_version": version,
            "recommendation_type": "music_to_movies",
            "language_filter": lang,
            "count": len(results),
            "results": results
        }

        # Cache result
        CacheService.set_cache(db, user_id, version, "music_to_movies", lang, response)
        return response

    @staticmethod
    def get_music_to_series(
        db: Session,
        user_id: str = "default_user",
        language_filter: Optional[str] = None
    ) -> Dict[str, Any]:
        """Music -> Web Series recommendations."""
        pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        version = pref.current_version if pref else 1
        lang = language_filter or (pref.preferred_language if pref else "All Languages")

        cached = CacheService.get_cache(db, user_id, version, "music_to_series", lang)
        if cached:
            return cached

        source_songs = RecommendationService._get_source_items(db, user_id, ["song"])
        candidate_series = db.query(EntertainmentItem).filter(EntertainmentItem.item_type == "series").all()

        results = engine.rank_candidates(
            source_items=source_songs,
            candidate_items=candidate_series,
            target_item_type="series",
            language_filter=lang,
            top_k=8
        )

        response = {
            "preference_version": version,
            "recommendation_type": "music_to_series",
            "language_filter": lang,
            "count": len(results),
            "results": results
        }

        CacheService.set_cache(db, user_id, version, "music_to_series", lang, response)
        return response

    @staticmethod
    def get_cinema_to_music(
        db: Session,
        user_id: str = "default_user",
        language_filter: Optional[str] = None
    ) -> Dict[str, Any]:
        """Movies & Web Series -> Music recommendations (Reverse Recommendations)."""
        pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        version = pref.current_version if pref else 1
        lang = language_filter or (pref.preferred_language if pref else "All Languages")

        cached = CacheService.get_cache(db, user_id, version, "cinema_to_music", lang)
        if cached:
            return cached

        source_cinema = RecommendationService._get_source_items(db, user_id, ["movie", "series"])
        candidate_songs = db.query(MusicItem).all()

        results = engine.rank_candidates(
            source_items=source_cinema,
            candidate_items=candidate_songs,
            target_item_type="song",
            language_filter=lang,
            top_k=10
        )

        response = {
            "preference_version": version,
            "recommendation_type": "cinema_to_music",
            "language_filter": lang,
            "count": len(results),
            "results": results
        }

        CacheService.set_cache(db, user_id, version, "cinema_to_music", lang, response)
        return response

    @staticmethod
    def get_mood_to_story(
        db: Session,
        song_ids: List[str],
        manual_mood: Optional[str] = None,
        intensity: float = 1.0,
        language: str = "All Languages",
        user_id: str = "default_user"
    ) -> Dict[str, Any]:
        """Mood Lab: Discover matching stories from selected songs or manual mood input."""
        pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        version = pref.current_version if pref else 1

        selected_songs = []
        if song_ids:
            selected_songs = db.query(MusicItem).filter(MusicItem.id.in_(song_ids)).all()

        analyzed_moods = []
        energies = []
        valences = []
        source_genres = []
        source_themes = []
        source_titles = []

        for s in selected_songs:
            analyzed_moods.extend(s.mood_tags)
            source_genres.extend(s.genres)
            source_themes.extend(s.themes)
            source_titles.append(s.title)
            af = s.audio_features
            energies.append(af.get("energy", 0.5))
            valences.append(af.get("valence", 0.5))

        if manual_mood:
            analyzed_moods.append(manual_mood)

        if not analyzed_moods:
            analyzed_moods = ["Dreamy", "Mysterious"]

        avg_energy = float(sum(energies) / len(energies)) if energies else 0.5
        avg_valence = float(sum(valences) / len(valences)) if valences else 0.5

        # Construct synthetic source profile for matcher
        synthetic_source = [{
            "title": ", ".join(source_titles) if source_titles else "Mood Selection",
            "genres": source_genres or ["Soundtrack", "Atmospheric"],
            "mood_profile": analyzed_moods,
            "themes": source_themes or ["journey", "emotion", "destiny"],
            "description": f"Target vibe with {', '.join(analyzed_moods)} mood and {intensity} intensity."
        }]

        candidate_movies = db.query(EntertainmentItem).filter(EntertainmentItem.item_type == "movie").all()
        candidate_series = db.query(EntertainmentItem).filter(EntertainmentItem.item_type == "series").all()

        matching_movies = engine.rank_candidates(
            source_items=synthetic_source,
            candidate_items=candidate_movies,
            target_item_type="movie",
            language_filter=language,
            top_k=4
        )

        matching_series = engine.rank_candidates(
            source_items=synthetic_source,
            candidate_items=candidate_series,
            target_item_type="series",
            language_filter=language,
            top_k=4
        )

        archetype = "The Nocturne Seeker"
        if avg_energy > 0.7:
            archetype = "The Defiant Rebel"
        elif avg_valence > 0.6:
            archetype = "The Radiant Optimist"
        elif "Melancholic" in analyzed_moods:
            archetype = "The Poetic Solitary"

        explanation = (
            f"Synthesized from your chosen mood signals ({', '.join(set(analyzed_moods))}) "
            f"with energy level {round(avg_energy, 2)} and valence {round(avg_valence, 2)}."
        )

        return {
            "preference_version": version,
            "analyzed_moods": list(set(analyzed_moods)),
            "detected_energy": round(avg_energy, 2),
            "detected_valence": round(avg_valence, 2),
            "matching_movies": matching_movies,
            "matching_series": matching_series,
            "story_archetype": archetype,
            "explanation": explanation
        }
