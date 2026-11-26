"""
Pydantic Schemas for VibeVerse AI API requests and responses.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class PreferenceItemCreate(BaseModel):
    item_id: str
    item_type: str = Field(..., description="'song', 'movie', or 'series'")
    interaction: str = Field("favorite", description="'favorite', 'liked', or 'disliked'")
    rating: Optional[float] = Field(None, ge=0.5, le=5.0)


class PreferenceRatingUpdate(BaseModel):
    item_id: str
    item_type: str
    rating: float = Field(..., ge=0.5, le=5.0)


class PreferenceLanguageUpdate(BaseModel):
    preferred_language: str = Field(..., description="'All Languages', 'English', or 'Hindi'")


class PreferenceMoodsUpdate(BaseModel):
    moods: List[str] = Field(default_factory=list)


class PreferenceItemResponse(BaseModel):
    item_id: str
    item_type: str
    interaction: str
    rating: Optional[float] = None
    title: Optional[str] = None
    original_title: Optional[str] = None
    subtitle: Optional[str] = None
    language: Optional[str] = None
    genres: List[str] = Field(default_factory=list)
    mood_tags: List[str] = Field(default_factory=list)


class PreferenceStateResponse(BaseModel):
    user_id: str
    current_version: int
    preferred_language: str
    selected_moods: List[str]
    items: List[PreferenceItemResponse]
    updated_at: str


class ExplanationDetail(BaseModel):
    shared_genres: List[str] = Field(default_factory=list)
    matching_moods: List[str] = Field(default_factory=list)
    thematic_resonance: List[str] = Field(default_factory=list)
    language_match: bool = True
    contributing_favorites: List[str] = Field(default_factory=list)
    summary_text: str


class RecommendationCard(BaseModel):
    id: str
    title: str
    original_title: Optional[str] = None
    item_type: str
    language: str
    year: Optional[int] = None
    director_or_artist: Optional[str] = None
    match_score: float
    genres: List[str] = Field(default_factory=list)
    moods: List[str] = Field(default_factory=list)
    themes: List[str] = Field(default_factory=list)
    description: Optional[str] = None
    explanation: ExplanationDetail


class RecommendationResponse(BaseModel):
    preference_version: int
    recommendation_type: str
    language_filter: str
    count: int
    results: List[RecommendationCard]


class MoodToStoryRequest(BaseModel):
    song_ids: List[str] = Field(default_factory=list)
    manual_mood: Optional[str] = None
    intensity: float = 1.0
    language: str = "All Languages"


class MoodToStoryResponse(BaseModel):
    preference_version: int
    analyzed_moods: List[str]
    detected_energy: float
    detected_valence: float
    matching_movies: List[RecommendationCard]
    matching_series: List[RecommendationCard]
    story_archetype: str
    explanation: str


class CollectionItemCreate(BaseModel):
    item_id: str
    item_type: str
    title: str
    subtitle: Optional[str] = None
    language: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class CollectionItemResponse(BaseModel):
    id: int
    item_id: str
    item_type: str
    title: str
    subtitle: Optional[str] = None
    language: Optional[str] = None
    metadata: Dict[str, Any]
    created_at: str
