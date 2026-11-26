"""
Data Service: Seeds and manages initial bilingual catalog items in the SQLite database.
"""

import json
import os
from sqlalchemy.orm import Session
from backend.models.entities import MusicItem, EntertainmentItem, UserPreference


def seed_database_if_needed(db: Session):
    """Seed songs, movies, series, and initial user preference record if empty."""
    # Ensure default user preference exists
    user_pref = db.query(UserPreference).filter(UserPreference.user_id == "default_user").first()
    if not user_pref:
        user_pref = UserPreference(
            user_id="default_user",
            current_version=1,
            preferred_language="All Languages",
            selected_moods_json="[]"
        )
        db.add(user_pref)
        db.commit()

    # Check if music items exist
    if db.query(MusicItem).count() == 0:
        songs_file = os.path.join("data", "sample", "songs.json")
        if os.path.exists(songs_file):
            with open(songs_file, "r", encoding="utf-8") as f:
                songs = json.load(f)
            for s in songs:
                item = MusicItem(
                    id=s["id"],
                    title=s["title"],
                    original_title=s.get("original_title", s["title"]),
                    artist=s["artist"],
                    album=s.get("album"),
                    language=s["language"],
                    year=s.get("year"),
                    genres_json=json.dumps(s.get("genres", []), ensure_ascii=False),
                    mood_tags_json=json.dumps(s.get("mood_tags", []), ensure_ascii=False),
                    audio_features_json=json.dumps(s.get("audio_features", {}), ensure_ascii=False),
                    description=s.get("description", ""),
                    themes_json=json.dumps(s.get("themes", []), ensure_ascii=False),
                )
                db.add(item)
            db.commit()

    # Check if entertainment items exist
    if db.query(EntertainmentItem).count() == 0:
        # Load movies
        movies_file = os.path.join("data", "sample", "movies.json")
        if os.path.exists(movies_file):
            with open(movies_file, "r", encoding="utf-8") as f:
                movies = json.load(f)
            for m in movies:
                item = EntertainmentItem(
                    id=m["id"],
                    item_type="movie",
                    title=m["title"],
                    original_title=m.get("original_title", m["title"]),
                    director=m.get("director"),
                    language=m["language"],
                    year=m.get("year"),
                    seasons=None,
                    rating=m.get("rating"),
                    genres_json=json.dumps(m.get("genres", []), ensure_ascii=False),
                    mood_profile_json=json.dumps(m.get("mood_profile", []), ensure_ascii=False),
                    themes_json=json.dumps(m.get("themes", []), ensure_ascii=False),
                    description=m.get("description", ""),
                )
                db.add(item)
            db.commit()

        # Load series
        series_file = os.path.join("data", "sample", "series.json")
        if os.path.exists(series_file):
            with open(series_file, "r", encoding="utf-8") as f:
                series_list = json.load(f)
            for s in series_list:
                item = EntertainmentItem(
                    id=s["id"],
                    item_type="series",
                    title=s["title"],
                    original_title=s.get("original_title", s["title"]),
                    director=None,
                    language=s["language"],
                    year=s.get("year"),
                    seasons=s.get("seasons", 1),
                    rating=s.get("rating"),
                    genres_json=json.dumps(s.get("genres", []), ensure_ascii=False),
                    mood_profile_json=json.dumps(s.get("mood_profile", []), ensure_ascii=False),
                    themes_json=json.dumps(s.get("themes", []), ensure_ascii=False),
                    description=s.get("description", ""),
                )
                db.add(item)
            db.commit()
