"""
SQLAlchemy ORM Entities for VibeVerse AI.
Includes versioned user preferences, items, collections, profile snapshots, and cache records.
"""

from datetime import datetime, timezone
import json
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    DateTime,
    Text,
    ForeignKey,
    Index
)
from sqlalchemy.orm import relationship
from backend.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class MusicItem(Base):
    __tablename__ = "music_items"

    id = Column(String(64), primary_key=True)
    title = Column(String(255), nullable=False, index=True)
    original_title = Column(String(255), nullable=True)
    artist = Column(String(255), nullable=False, index=True)
    album = Column(String(255), nullable=True)
    language = Column(String(50), nullable=False, index=True)  # "English", "Hindi"
    year = Column(Integer, nullable=True)
    genres_json = Column(Text, nullable=False, default="[]")
    mood_tags_json = Column(Text, nullable=False, default="[]")
    audio_features_json = Column(Text, nullable=False, default="{}")
    description = Column(Text, nullable=True)
    themes_json = Column(Text, nullable=False, default="[]")

    @property
    def genres(self):
        return json.loads(self.genres_json or "[]")

    @property
    def mood_tags(self):
        return json.loads(self.mood_tags_json or "[]")

    @property
    def audio_features(self):
        return json.loads(self.audio_features_json or "{}")

    @property
    def themes(self):
        return json.loads(self.themes_json or "[]")


class EntertainmentItem(Base):
    __tablename__ = "entertainment_items"

    id = Column(String(64), primary_key=True)
    item_type = Column(String(32), nullable=False, index=True)  # "movie", "series"
    title = Column(String(255), nullable=False, index=True)
    original_title = Column(String(255), nullable=True)
    director = Column(String(255), nullable=True)
    language = Column(String(50), nullable=False, index=True)  # "English", "Hindi"
    year = Column(Integer, nullable=True)
    seasons = Column(Integer, nullable=True)
    rating = Column(Float, nullable=True)
    genres_json = Column(Text, nullable=False, default="[]")
    mood_profile_json = Column(Text, nullable=False, default="[]")
    themes_json = Column(Text, nullable=False, default="[]")
    description = Column(Text, nullable=True)

    @property
    def genres(self):
        return json.loads(self.genres_json or "[]")

    @property
    def mood_profile(self):
        return json.loads(self.mood_profile_json or "[]")

    @property
    def themes(self):
        return json.loads(self.themes_json or "[]")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    user_id = Column(String(64), primary_key=True, default="default_user")
    current_version = Column(Integer, nullable=False, default=1)
    preferred_language = Column(String(50), nullable=False, default="All Languages")
    selected_moods_json = Column(Text, nullable=False, default="[]")
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    items = relationship("PreferenceItem", back_populates="user_preference", cascade="all, delete-orphan")

    @property
    def selected_moods(self):
        return json.loads(self.selected_moods_json or "[]")


class PreferenceItem(Base):
    __tablename__ = "preference_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(64), ForeignKey("user_preferences.user_id"), nullable=False, index=True)
    item_id = Column(String(64), nullable=False, index=True)
    item_type = Column(String(32), nullable=False, index=True)  # "song", "movie", "series"
    interaction = Column(String(32), nullable=False, default="favorite")  # "favorite", "liked", "disliked"
    rating = Column(Float, nullable=True)  # 1.0 to 5.0 scale
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    user_preference = relationship("UserPreference", back_populates="items")

    __table_args__ = (
        Index("idx_user_item_type", "user_id", "item_id", "item_type", unique=True),
    )


class SavedCollection(Base):
    __tablename__ = "saved_collections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(64), nullable=False, index=True, default="default_user")
    item_id = Column(String(64), nullable=False)
    item_type = Column(String(32), nullable=False)  # "song", "movie", "series", "recommendation"
    title = Column(String(255), nullable=False)
    subtitle = Column(String(255), nullable=True)
    language = Column(String(50), nullable=True)
    metadata_json = Column(Text, nullable=False, default="{}")
    created_at = Column(DateTime, default=utc_now)

    __table_args__ = (
        Index("idx_user_collection_item", "user_id", "item_id", "item_type", unique=True),
    )


class ProfileSnapshot(Base):
    __tablename__ = "profile_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(64), nullable=False, index=True, default="default_user")
    preference_version = Column(Integer, nullable=False, index=True)
    music_profile_json = Column(Text, nullable=False, default="{}")
    entertainment_profile_json = Column(Text, nullable=False, default="{}")
    analytics_json = Column(Text, nullable=False, default="{}")
    created_at = Column(DateTime, default=utc_now)


class RecommendationCache(Base):
    __tablename__ = "recommendation_caches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    cache_key = Column(String(255), nullable=False, unique=True, index=True)
    user_id = Column(String(64), nullable=False, index=True)
    preference_version = Column(Integer, nullable=False, index=True)
    recommendation_type = Column(String(64), nullable=False)
    language_filter = Column(String(50), nullable=False)
    results_json = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utc_now)
