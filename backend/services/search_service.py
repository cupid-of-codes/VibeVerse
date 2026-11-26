"""
Unified Bilingual Search Service for VibeVerse AI.
Searches across songs, movies, series, artists, genres, and moods.
Supports English and Hindi (Devanagari and Latin script).
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from backend.models.entities import MusicItem, EntertainmentItem
from backend.ml.multilingual_processing import normalize_multilingual_text


class SearchService:
    @staticmethod
    def search(
        db: Session,
        query: str,
        category: str = "all",  # "all", "songs", "movies", "series"
        language: str = "All Languages",
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Perform unified bilingual search across music and entertainment items."""
        query_norm = normalize_multilingual_text(query)
        results = []

        # 1. Search Songs
        if category in ("all", "songs"):
            song_query = db.query(MusicItem)
            if language != "All Languages":
                song_query = song_query.filter(MusicItem.language == language)
            
            songs = song_query.all()
            for s in songs:
                combined = f"{s.title} {s.original_title or ''} {s.artist} {' '.join(s.genres)} {' '.join(s.mood_tags)}"
                combined_norm = normalize_multilingual_text(combined)
                if not query_norm or query_norm in combined_norm:
                    results.append({
                        "id": s.id,
                        "item_type": "song",
                        "title": s.title,
                        "original_title": s.original_title,
                        "subtitle": s.artist,
                        "language": s.language,
                        "year": s.year,
                        "genres": s.genres,
                        "mood_tags": s.mood_tags,
                        "description": s.description
                    })

        # 2. Search Cinema (Movies & Series)
        if category in ("all", "movies", "series"):
            ent_query = db.query(EntertainmentItem)
            if category == "movies":
                ent_query = ent_query.filter(EntertainmentItem.item_type == "movie")
            elif category == "series":
                ent_query = ent_query.filter(EntertainmentItem.item_type == "series")

            if language != "All Languages":
                ent_query = ent_query.filter(EntertainmentItem.language == language)

            items = ent_query.all()
            for it in items:
                subtitle = it.director if it.item_type == "movie" else f"{it.seasons} Seasons"
                combined = f"{it.title} {it.original_title or ''} {subtitle or ''} {' '.join(it.genres)} {' '.join(it.mood_profile)} {' '.join(it.themes)}"
                combined_norm = normalize_multilingual_text(combined)
                if not query_norm or query_norm in combined_norm:
                    results.append({
                        "id": it.id,
                        "item_type": it.item_type,
                        "title": it.title,
                        "original_title": it.original_title,
                        "subtitle": subtitle,
                        "language": it.language,
                        "year": it.year,
                        "rating": it.rating,
                        "genres": it.genres,
                        "mood_tags": it.mood_profile,
                        "description": it.description
                    })

        return results[:limit]
