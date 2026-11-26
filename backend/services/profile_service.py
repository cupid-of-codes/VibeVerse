"""
Profile Service: Derives and caches music and entertainment personality profiles
with strict preference version stamps and dependency-aware recalculations.
"""

import json
from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from backend.models.entities import (
    UserPreference,
    PreferenceItem,
    MusicItem,
    EntertainmentItem,
    ProfileSnapshot
)
from backend.ml.clustering import PersonalityAnalyzer


class ProfileService:
    @staticmethod
    def get_or_calculate_profile(db: Session, user_id: str = "default_user") -> Tuple[Dict[str, Any], int]:
        """Fetch current calculated profile for the user, recalculating if snapshot is missing or stale."""
        user_pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        if not user_pref:
            user_pref = UserPreference(user_id=user_id, current_version=1)
            db.add(user_pref)
            db.commit()

        curr_version = user_pref.current_version

        # Look for existing snapshot matching current version
        snapshot = db.query(ProfileSnapshot).filter(
            ProfileSnapshot.user_id == user_id,
            ProfileSnapshot.preference_version == curr_version
        ).first()

        if snapshot:
            return {
                "user_id": user_id,
                "preference_version": curr_version,
                "music_profile": json.loads(snapshot.music_profile_json),
                "entertainment_profile": json.loads(snapshot.entertainment_profile_json),
                "analytics": json.loads(snapshot.analytics_json),
                "preferred_language": user_pref.preferred_language,
                "selected_moods": user_pref.selected_moods
            }, curr_version

        # Snapshot is stale or doesn't exist -> recalculate!
        return ProfileService.recalculate_profile(db, user_id, curr_version)

    @staticmethod
    def recalculate_profile(db: Session, user_id: str, current_version: int) -> Tuple[Dict[str, Any], int]:
        """Compute fresh profile representations from DB preference items."""
        pref_items = db.query(PreferenceItem).filter(PreferenceItem.user_id == user_id).all()
        
        # Collect music preferences
        favorite_songs = []
        favorite_cinema = []

        for pi in pref_items:
            if pi.item_type == "song":
                song = db.query(MusicItem).filter(MusicItem.id == pi.item_id).first()
                if song:
                    favorite_songs.append({
                        "id": song.id,
                        "title": song.title,
                        "artist": song.artist,
                        "language": song.language,
                        "genres": song.genres,
                        "mood_tags": song.mood_tags,
                        "audio_features": song.audio_features,
                        "themes": song.themes,
                        "interaction": pi.interaction,
                        "rating": pi.rating
                    })
            elif pi.item_type in ("movie", "series"):
                item = db.query(EntertainmentItem).filter(EntertainmentItem.id == pi.item_id).first()
                if item:
                    favorite_cinema.append({
                        "id": item.id,
                        "title": item.title,
                        "item_type": item.item_type,
                        "language": item.language,
                        "genres": item.genres,
                        "mood_profile": item.mood_profile,
                        "themes": item.themes,
                        "interaction": pi.interaction,
                        "rating": pi.rating
                    })

        # Calculate profiles
        music_profile = PersonalityAnalyzer.analyze_music_profile(favorite_songs)
        entertainment_profile = PersonalityAnalyzer.analyze_entertainment_profile(favorite_cinema, music_profile)

        # Generate analytics
        analytics = ProfileService._generate_analytics(favorite_songs, favorite_cinema, music_profile)

        user_pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
        pref_lang = user_pref.preferred_language if user_pref else "All Languages"
        selected_moods = user_pref.selected_moods if user_pref else []

        # Store fresh snapshot
        # Remove any previous snapshots for this user
        db.query(ProfileSnapshot).filter(ProfileSnapshot.user_id == user_id).delete()
        snapshot = ProfileSnapshot(
            user_id=user_id,
            preference_version=current_version,
            music_profile_json=json.dumps(music_profile, ensure_ascii=False),
            entertainment_profile_json=json.dumps(entertainment_profile, ensure_ascii=False),
            analytics_json=json.dumps(analytics, ensure_ascii=False)
        )
        db.add(snapshot)
        db.commit()

        result = {
            "user_id": user_id,
            "preference_version": current_version,
            "music_profile": music_profile,
            "entertainment_profile": entertainment_profile,
            "analytics": analytics,
            "preferred_language": pref_lang,
            "selected_moods": selected_moods
        }
        return result, current_version

    @staticmethod
    def _generate_analytics(songs: list, cinema: list, music_prof: dict) -> dict:
        """Create structured analytics for Chart.js visualizer."""
        # Genre distribution
        music_genres = {}
        for s in songs:
            for g in s.get("genres", []):
                music_genres[g] = music_genres.get(g, 0) + 1

        cinema_genres = {}
        for c in cinema:
            for g in c.get("genres", []):
                cinema_genres[g] = cinema_genres.get(g, 0) + 1

        # Mood distribution
        moods = dict(music_prof.get("mood_distribution", {}))

        # Language preference
        lang_counts = {"English": 0, "Hindi": 0}
        for item in songs + cinema:
            l = item.get("language")
            if l in lang_counts:
                lang_counts[l] += 1
            elif l:
                lang_counts[l] = 1

        total_items = len(songs) + len(cinema)

        return {
            "music_genres": music_genres,
            "cinema_genres": cinema_genres,
            "moods": moods,
            "languages": lang_counts,
            "total_preferences": total_items,
            "diversity_score": music_prof.get("diversity_score", 0.5),
            "audio_vibe": {
                "energy": music_prof.get("energy", 0.5),
                "valence": music_prof.get("valence", 0.5),
                "tempo": music_prof.get("tempo", 100.0)
            }
        }
